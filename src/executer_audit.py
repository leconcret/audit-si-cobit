"""
Exécute le programme de tests d'audit sur la base de la banque fictive et produit :
  - rapport/exceptions/Txx.csv      : le détail des anomalies de chaque test
  - rapport/synthese_constats.csv   : un tableau de synthèse (population, exceptions, criticité)
  - docs/matrice_controles.csv      : la matrice des contrôles (COBIT, ISO 27001, ITIL)
  - rapport/cartographie_risques.png: la carte des risques résiduels
  - rapport/rapport_audit.html et .md : le rapport d'audit avec constats et recommandations

Usage : python src/executer_audit.py
"""
import csv
import html
import re
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "data" / "banque_fictive.db"
SQL = RACINE / "sql"
SORTIE = RACINE / "rapport"
DOCS = RACINE / "docs"

NIVEAUX = [(12, "Critique", "#b3261e"), (8, "Élevé", "#e8710a"),
           (4, "Moyen", "#f2c94c"), (0, "Faible", "#4caf50")]


def lire_entete(texte: str) -> dict:
    """Lit les métadonnées « -- CLÉ: valeur » placées en tête de chaque fichier SQL."""
    meta = {}
    for cle, val in re.findall(r"^-- ([A-Z0-9]+): (.+)$", texte, re.M):
        meta[cle] = val.strip()
    meta["CRITERE"] = re.search(r"^-- Critère : (.+)$", texte, re.M).group(1)
    return meta


def pct(x: float) -> str:
    return f"{x * 100:.1f} %".replace(".", ",")


def probabilite(nb_exceptions: int, population: int) -> int:
    """Probabilité résiduelle (1 à 4) déduite du taux d'exception constaté."""
    if nb_exceptions == 0:
        return 1
    taux = nb_exceptions / max(population, 1)
    if taux < 0.05:
        return 2
    if taux < 0.15:
        return 3
    return 4


def niveau(score: int):
    for seuil, libelle, couleur in NIVEAUX:
        if score >= seuil:
            return libelle, couleur


def executer() -> list[dict]:
    risques = {r["test"]: r for r in csv.DictReader(open(DOCS / "cartographie_risques.csv",
                                                         encoding="utf-8"), delimiter=";")}
    (SORTIE / "exceptions").mkdir(parents=True, exist_ok=True)
    resultats = []
    with sqlite3.connect(BASE) as cx:
        for fichier in sorted(SQL.glob("T*.sql")):
            texte = fichier.read_text(encoding="utf-8")
            meta = lire_entete(texte)
            population = cx.execute(meta["POPULATION"]).fetchone()[0]
            cur = cx.execute(texte)
            colonnes = [d[0] for d in cur.description]
            lignes = cur.fetchall()
            with open(SORTIE / "exceptions" / f"{meta['ID']}.csv", "w", newline="",
                      encoding="utf-8-sig") as f:
                w = csv.writer(f, delimiter=";")
                w.writerow(colonnes)
                w.writerows(lignes)
            r = risques[meta["ID"]]
            impact = int(r["impact"])
            proba = probabilite(len(lignes), population)
            libelle, couleur = niveau(impact * proba)
            resultats.append({**r, **meta, "population": population, "exceptions": len(lignes),
                              "taux": len(lignes) / max(population, 1), "impact": impact,
                              "probabilite": proba, "score": impact * proba,
                              "niveau": libelle, "couleur": couleur, "colonnes": colonnes,
                              "lignes": lignes})
    return resultats


def ecrire_tableaux(res: list[dict]) -> None:
    with open(SORTIE / "synthese_constats.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Test", "Contrôle testé", "Population", "Exceptions", "Taux",
                    "Impact", "Probabilité", "Score", "Criticité", "Propriétaire"])
        for r in res:
            w.writerow([r["ID"], r["TITRE"], r["population"], r["exceptions"],
                        pct(r['taux']), r["impact"], r["probabilite"], r["score"],
                        r["niveau"], r["proprietaire"]])
    with open(DOCS / "matrice_controles.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Test", "Risque", "Contrôle attendu (critère)", "COBIT 2019",
                    "ISO/IEC 27001:2022 (annexe A)", "ITIL 4", "Procédure de test",
                    "Indicateur de risque (KRI)"])
        for r in res:
            w.writerow([r["ID"], r["risque"], r["CRITERE"], r["COBIT"], r["ISO27001"],
                        r["ITIL"], f"Requête sql/{r['ID']}_*.sql sur 100 % de la population",
                        r["kri"]])


def carte_risques(res: list[dict]) -> None:
    fig, ax = plt.subplots(figsize=(7, 5.6), dpi=150)
    for i in range(1, 5):
        for p in range(1, 5):
            ax.add_patch(plt.Rectangle((p - .5, i - .5), 1, 1, color=niveau(i * p)[1],
                                       alpha=.35, lw=0))
    cases = {}
    for r in res:
        cases.setdefault((r["probabilite"], r["impact"]), []).append(r["id_risque"])
    for (p, i), ids in cases.items():
        ax.text(p, i, "\n".join(", ".join(ids[k:k + 3]) for k in range(0, len(ids), 3)),
                ha="center", va="center", fontsize=9, fontweight="bold", color="#0b1736")
    ax.set_xlim(.5, 4.5); ax.set_ylim(.5, 4.5)
    ax.set_xticks(range(1, 5), ["Rare", "Possible", "Probable", "Quasi certain"])
    ax.set_yticks(range(1, 5), ["Mineur", "Modéré", "Majeur", "Critique"])
    ax.set_xlabel("Probabilité résiduelle (d'après le taux d'exception constaté)")
    ax.set_ylabel("Impact")
    ax.set_title("Cartographie des risques résiduels – BFL (période mai–nov. 2026)",
                 fontsize=10, color="#0b1736")
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    fig.savefig(SORTIE / "cartographie_risques.png")
    plt.close(fig)


def rapport(res: list[dict]) -> None:
    ordre = sorted(res, key=lambda r: -r["score"])
    compte = {n: sum(r["niveau"] == n for r in res) for _, n, _ in NIVEAUX}

    # ---- Markdown ----
    md = ["# Rapport d'audit des systèmes d'information – Banque Fictive de la Lagune (BFL)",
          "", "*Mission pédagogique sur données synthétiques – période auditée : 18 mai au 15 novembre 2026*",
          "", "## Synthèse", "",
          f"{len(res)} contrôles testés sur 100 % des populations. Constats : "
          + ", ".join(f"**{v} {k.lower()}**" for k, v in compte.items() if v) + ".", "",
          "| Test | Contrôle | Population | Exceptions | Criticité |", "|---|---|---:|---:|---|"]
    md += [f"| {r['ID']} | {r['TITRE']} | {r['population']} | {r['exceptions']} | {r['niveau']} |"
           for r in ordre]
    md += ["", "![Cartographie des risques](cartographie_risques.png)", "", "## Constats et recommandations", ""]
    for r in ordre:
        md += [f"### {r['ID']} – {r['TITRE']} ({r['niveau']})", "",
               f"- **Référentiels** : COBIT {r['COBIT']} · ISO 27001 {r['ISO27001']} · ITIL {r['ITIL']}",
               f"- **Critère** : {r['CRITERE']}",
               f"- **Constat** : {r['exceptions']} exception(s) sur {r['population']} ({pct(r['taux'])}).",
               f"- **Risque** : {r['risque']}",
               f"- **Recommandation** : {r['recommandation']}",
               f"- **Responsable** : {r['proprietaire']} · **Indicateur de suivi** : {r['kri']}",
               f"- Détail : `rapport/exceptions/{r['ID']}.csv`", ""]
    (SORTIE / "rapport_audit.md").write_text("\n".join(md), encoding="utf-8")

    # ---- HTML ----
    e = html.escape
    lignes_synthese = "".join(
        f"<tr><td>{r['ID']}</td><td>{e(r['TITRE'])}</td><td class=n>{r['population']}</td>"
        f"<td class=n>{r['exceptions']}</td><td class=n>{pct(r['taux'])}</td>"
        f"<td><span class=badge style='background:{r['couleur']}'>{r['niveau']}</span></td></tr>"
        for r in ordre)
    blocs = []
    for r in ordre:
        apercu = "".join("<tr>" + "".join(f"<td>{e(str(v))}</td>" for v in l) + "</tr>"
                         for l in r["lignes"][:5])
        suite = (f"<p class=petit>… et {len(r['lignes']) - 5} autre(s) – voir "
                 f"rapport/exceptions/{r['ID']}.csv</p>") if len(r["lignes"]) > 5 else ""
        blocs.append(f"""
<section class=constat style="border-left-color:{r['couleur']}">
 <h3>{r['ID']} – {e(r['TITRE'])} <span class=badge style="background:{r['couleur']}">{r['niveau']}</span></h3>
 <p class=ref>COBIT 2019 : {e(r['COBIT'])}<br>ISO/IEC 27001:2022 : {e(r['ISO27001'])}<br>ITIL 4 : {e(r['ITIL'])}</p>
 <p><b>Critère.</b> {e(r['CRITERE'])}</p>
 <p><b>Constat.</b> {r['exceptions']} exception(s) sur une population de {r['population']} ({pct(r['taux'])}).</p>
 <p><b>Risque.</b> {e(r['risque'])}</p>
 <p><b>Recommandation.</b> {e(r['recommandation'])}</p>
 <p><b>Responsable :</b> {e(r['proprietaire'])} · <b>Indicateur :</b> {e(r['kri'])}</p>
 {"<table class=detail><tr>" + "".join(f"<th>{e(c)}</th>" for c in r['colonnes']) + "</tr>" + apercu + "</table>" + suite if r['lignes'] else ""}
</section>""")
    page = f"""<!doctype html><html lang=fr><head><meta charset=utf-8>
<title>Rapport d'audit SI – BFL</title><style>
body{{font-family:Inter,Segoe UI,Arial,sans-serif;color:#1d2433;max-width:1000px;margin:auto;padding:24px;background:#fff}}
h1{{color:#0b1736;font-size:24px;border-bottom:3px solid #4fa3e0;padding-bottom:8px}}
h2{{color:#0b1736;margin-top:32px}} h3{{color:#0b1736;font-size:16px}}
table{{border-collapse:collapse;width:100%;font-size:13px}} th{{background:#0b1736;color:#fff;text-align:left;padding:6px}}
td{{border-bottom:1px solid #e3e8ef;padding:5px 6px}} td.n{{text-align:right}}
.badge{{color:#fff;border-radius:10px;padding:2px 9px;font-size:12px;font-weight:600}}
.constat{{border-left:5px solid;padding:4px 16px;margin:18px 0;background:#f7f9fc}}
.ref{{font-size:12px;color:#4a5568}} .petit{{font-size:12px;color:#4a5568}}
.detail{{font-size:11px;margin-top:8px}} .detail th{{background:#2a7cc7}}
.avert{{background:#fff7e0;border:1px solid #f2c94c;padding:8px 12px;font-size:13px}}
</style></head><body>
<h1>Rapport d'audit des systèmes d'information<br><small>Banque Fictive de la Lagune (BFL)</small></h1>
<p class=avert>Mission pédagogique réalisée sur des <b>données entièrement synthétiques</b>. La BFL n'existe pas.
Période auditée : 18 mai – 15 novembre 2026. Approche par les risques, tests sur 100 % des populations.</p>
<h2>1. Synthèse</h2>
<p>{len(res)} contrôles testés. Constats : {", ".join(f"<b>{v} {k.lower()}</b>" for k, v in compte.items() if v)}.</p>
<table><tr><th>Test</th><th>Contrôle testé</th><th>Population</th><th>Exceptions</th><th>Taux</th><th>Criticité</th></tr>
{lignes_synthese}</table>
<h2>2. Cartographie des risques résiduels</h2>
<img src="cartographie_risques.png" style="max-width:640px;width:100%">
<h2>3. Constats et recommandations (par ordre de criticité)</h2>
{''.join(blocs)}
<h2>4. Suivi des recommandations</h2>
<p>Chaque recommandation est assortie d'un responsable et d'un indicateur de risque (KRI).
Les mêmes requêtes peuvent être rejouées à chaque trimestre pour mesurer la mise en œuvre
(audit continu).</p>
</body></html>"""
    (SORTIE / "rapport_audit.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    resultats = executer()
    ecrire_tableaux(resultats)
    carte_risques(resultats)
    rapport(resultats)
    print(f"{'Test':<5} {'Population':>10} {'Exceptions':>10}  Criticité")
    for r in resultats:
        print(f"{r['ID']:<5} {r['population']:>10} {r['exceptions']:>10}  {r['niveau']}")
    print("Rapport : rapport/rapport_audit.html")
