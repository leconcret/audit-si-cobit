"""
Génère la base de données synthétique de la « Banque Fictive de la Lagune » (BFL).

Toutes les données sont inventées. Des anomalies sont volontairement injectées
pour que les tests d'audit aient quelque chose à détecter, comme dans une vraie
mission où l'auditeur ne sait pas à l'avance ce qu'il va trouver.

Usage : python src/generer_donnees.py
"""
import random
import unicodedata
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "data" / "banque_fictive.db"
DATE_ARRETE = date(2026, 11, 15)          # date de fin de la période auditée
DEBUT_PERIODE = date(2026, 5, 18)         # période auditée : 6 mois
rnd = random.Random(42)                   # graine fixe : résultats reproductibles

PRENOMS = ["Koffi", "Aya", "Yao", "Adjoua", "Kouadio", "Affoué", "Konan", "Amenan",
           "Moussa", "Fatou", "Ibrahim", "Mariam", "Serge", "Nadège", "Didier",
           "Estelle", "Hervé", "Carine", "Arnaud", "Prisca"]
NOMS = ["Kouassi", "Koné", "Yao", "Traoré", "Ouattara", "N'Guessan", "Bamba",
        "Coulibaly", "Diabaté", "Kouamé", "Aka", "Touré", "Gbagbo", "Brou", "Assi"]
DIRECTIONS = {
    "DSI": ["Administrateur système", "Administrateur base de données",
            "Développeur", "Technicien support", "Responsable réseau"],
    "Opérations": ["Opérateur virements", "Superviseur opérations"],
    "Crédit": ["Analyste crédit", "Chargé de recouvrement"],
    "Comptabilité": ["Comptable", "Contrôleur de gestion"],
    "Agences": ["Chargé de clientèle", "Caissier", "Chef d'agence"],
    "Conformité": ["Chargé de conformité"],
    "RH": ["Gestionnaire RH"],
}
# rôles attribués selon le poste : (application, rôle, privilégié)
ROLES_PAR_POSTE = {
    "Administrateur système": [("RESEAU", "ADMIN_SYSTEME", 1), ("MESSAGERIE", "ADMIN_MESSAGERIE", 1)],
    "Administrateur base de données": [("CORE_BANKING", "ADMIN_BDD", 1)],
    "Développeur": [("CORE_BANKING", "DEVELOPPEUR", 0)],
    "Technicien support": [("RESEAU", "SUPPORT_N1", 0)],
    "Responsable réseau": [("RESEAU", "ADMIN_RESEAU", 1)],
    "Opérateur virements": [("CORE_BANKING", "SAISIE_VIREMENT", 0)],
    "Superviseur opérations": [("CORE_BANKING", "VALIDATION_VIREMENT", 0)],
    "Analyste crédit": [("CORE_BANKING", "CONSULTATION_CLIENT", 0)],
    "Chargé de recouvrement": [("CORE_BANKING", "CONSULTATION_CLIENT", 0)],
    "Comptable": [("COMPTABILITE", "SAISIE_ECRITURE", 0)],
    "Contrôleur de gestion": [("COMPTABILITE", "VALIDATION_ECRITURE", 0)],
    "Chargé de clientèle": [("CORE_BANKING", "OUVERTURE_COMPTE", 0)],
    "Caissier": [("CORE_BANKING", "CAISSE", 0)],
    "Chef d'agence": [("CORE_BANKING", "VALIDATION_VIREMENT", 0)],
    "Chargé de conformité": [("CORE_BANKING", "CONSULTATION_CLIENT", 0)],
    "Gestionnaire RH": [("RH", "GESTION_PAIE", 0)],
}


def jour_aleatoire(debut: date, fin: date) -> date:
    return debut + timedelta(days=rnd.randint(0, (fin - debut).days))


def creer_schema(cx: sqlite3.Connection) -> None:
    cx.executescript("""
    DROP TABLE IF EXISTS employes;          DROP TABLE IF EXISTS comptes_si;
    DROP TABLE IF EXISTS roles_incompatibles; DROP TABLE IF EXISTS changements;
    DROP TABLE IF EXISTS incidents;         DROP TABLE IF EXISTS sauvegardes;
    DROP TABLE IF EXISTS transactions;      DROP TABLE IF EXISTS sla_incidents;

    CREATE TABLE employes (
        matricule TEXT PRIMARY KEY, nom TEXT, direction TEXT, poste TEXT,
        statut TEXT CHECK (statut IN ('actif','sorti')), date_sortie TEXT);

    CREATE TABLE comptes_si (
        id INTEGER PRIMARY KEY, login TEXT, matricule TEXT REFERENCES employes,
        application TEXT, role TEXT, privilegie INTEGER, mfa INTEGER,
        date_creation TEXT, derniere_connexion TEXT, actif INTEGER);

    CREATE TABLE roles_incompatibles (
        role_a TEXT, role_b TEXT, risque TEXT);

    CREATE TABLE changements (
        ref TEXT PRIMARY KEY, application TEXT, description TEXT,
        date_mise_en_prod TEXT, demandeur TEXT, approbateur TEXT,
        teste INTEGER, urgence INTEGER);

    CREATE TABLE sla_incidents (priorite TEXT PRIMARY KEY, delai_heures INTEGER);

    CREATE TABLE incidents (
        ref TEXT PRIMARY KEY, application TEXT, priorite TEXT,
        date_ouverture TEXT, date_resolution TEXT);

    CREATE TABLE sauvegardes (
        id INTEGER PRIMARY KEY, date_sauvegarde TEXT, systeme TEXT,
        statut TEXT CHECK (statut IN ('succes','echec')), test_restauration INTEGER);

    CREATE TABLE transactions (
        ref TEXT PRIMARY KEY, compte_client TEXT, montant_fcfa INTEGER,
        date_heure TEXT, saisi_par TEXT, valide_par TEXT);
    """)


def generer(cx: sqlite3.Connection) -> None:
    # ---------- Employés ----------
    employes = []
    n = 0
    for direction, postes in DIRECTIONS.items():
        effectif = {"Agences": 40, "Opérations": 14, "DSI": 16}.get(direction, 8)
        for _ in range(effectif):
            n += 1
            poste = rnd.choice(postes)
            employes.append([f"BFL{n:04d}", f"{rnd.choice(PRENOMS)} {rnd.choice(NOMS)}",
                             direction, poste, "actif", None])
    # garantir quelques profils clés
    employes[40][3] = "Administrateur système"; employes[40][2] = "DSI"
    # 9 départs pendant la période
    for e in rnd.sample(employes, 9):
        e[4] = "sorti"
        e[5] = jour_aleatoire(DEBUT_PERIODE, DATE_ARRETE - timedelta(days=10)).isoformat()
    cx.executemany("INSERT INTO employes VALUES (?,?,?,?,?,?)", employes)

    # ---------- Comptes informatiques ----------
    comptes = []
    cid = 0
    for mat, nom, direction, poste, statut, sortie in employes:
        brut = (nom.split()[0][0] + nom.split()[1]).lower().replace("'", "")
        login = unicodedata.normalize("NFKD", brut).encode("ascii", "ignore").decode() + mat[-3:]
        roles = list(ROLES_PAR_POSTE[poste]) + [("MESSAGERIE", "UTILISATEUR", 0)]
        for app, role, priv in roles:
            cid += 1
            creation = jour_aleatoire(date(2019, 1, 1), date(2026, 3, 1))
            derniere = jour_aleatoire(DATE_ARRETE - timedelta(days=20), DATE_ARRETE)
            actif = 1
            if statut == "sorti":
                actif = 0                     # cas normal : compte désactivé au départ
                derniere = date.fromisoformat(sortie)
            mfa = 1 if priv else rnd.choice([0, 1])
            comptes.append([cid, login, mat, app, role, priv, mfa,
                            creation.isoformat(), derniere.isoformat(), actif])

    # Anomalie 1 : comptes d'employés sortis restés actifs (dont un avec connexion après départ)
    sortis = [c for c in comptes if c[9] == 0]
    for c in rnd.sample(sortis, 5):
        c[9] = 1
    c = [c for c in comptes if c[9] == 1 and c[2] in {e[0] for e in employes if e[4] == "sorti"}][0]
    sortie = next(e[5] for e in employes if e[0] == c[2])
    c[8] = (date.fromisoformat(sortie) + timedelta(days=12)).isoformat()

    # Anomalie 2 : comptes à privilèges sans authentification forte
    privs = [c for c in comptes if c[5] == 1 and c[9] == 1]
    for c in rnd.sample(privs, 3):
        c[6] = 0

    # Anomalie 3 : comptes dormants (> 90 jours sans connexion) toujours actifs
    actifs = [c for c in comptes if c[9] == 1 and c[5] == 0]
    for c in rnd.sample(actifs, 11):
        c[8] = (DATE_ARRETE - timedelta(days=rnd.randint(95, 400))).isoformat()

    # Anomalie 4 : cumul de rôles incompatibles (séparation des tâches)
    saisie = [c for c in comptes if c[4] == "SAISIE_VIREMENT" and c[9] == 1]
    for c in rnd.sample(saisie, 3):
        cid += 1
        comptes.append([cid, c[1], c[2], "CORE_BANKING", "VALIDATION_VIREMENT", 0, c[6],
                        "2025-06-10", c[8], 1])
    dev = [c for c in comptes if c[4] == "DEVELOPPEUR" and c[9] == 1][0]
    cid += 1
    comptes.append([cid, dev[1], dev[2], "CORE_BANKING", "ADMIN_BDD", 1, 1,
                    "2026-02-03", dev[8], 1])
    cx.executemany("INSERT INTO comptes_si VALUES (?,?,?,?,?,?,?,?,?,?)", comptes)

    cx.executemany("INSERT INTO roles_incompatibles VALUES (?,?,?)", [
        ("SAISIE_VIREMENT", "VALIDATION_VIREMENT",
         "Une même personne peut initier et valider un virement (fraude interne)"),
        ("DEVELOPPEUR", "ADMIN_BDD",
         "Un développeur peut modifier directement les données de production"),
        ("SAISIE_ECRITURE", "VALIDATION_ECRITURE",
         "Une même personne peut passer et valider une écriture comptable"),
    ])

    # ---------- Gestion des changements ----------
    dsi = [e for e in employes if e[2] == "DSI" and e[4] == "actif"]
    applis = ["CORE_BANKING", "RESEAU", "MESSAGERIE", "COMPTABILITE", "RH"]
    objets = ["Correctif de sécurité", "Montée de version", "Nouveau rapport",
              "Modification de paramétrage", "Ajout de règle pare-feu", "Correction d'anomalie"]
    chgs = []
    for i in range(1, 85):
        dem, app_ = rnd.sample(dsi, 2)
        chgs.append([f"CHG-2026-{i:03d}", rnd.choice(applis), rnd.choice(objets),
                     jour_aleatoire(DEBUT_PERIODE, DATE_ARRETE).isoformat(),
                     dem[0], app_[0], 1, 1 if rnd.random() < 0.08 else 0])
    for c in rnd.sample(chgs, 5):
        c[5] = None                      # Anomalie 5a : pas d'approbation
    for c in rnd.sample([c for c in chgs if c[5]], 3):
        c[5] = c[4]                      # Anomalie 5b : auto-approbation
    for c in rnd.sample([c for c in chgs if c[7] == 0], 6):
        c[6] = 0                         # Anomalie 6 : mise en production sans test
    cx.executemany("INSERT INTO changements VALUES (?,?,?,?,?,?,?,?)", chgs)

    # ---------- Incidents (ITIL : gestion des incidents) ----------
    cx.executemany("INSERT INTO sla_incidents VALUES (?,?)",
                   [("P1", 4), ("P2", 8), ("P3", 72), ("P4", 120)])
    sla = {"P1": 4, "P2": 8, "P3": 72, "P4": 120}
    incs = []
    for i in range(1, 161):
        prio = rnd.choices(["P1", "P2", "P3", "P4"], [5, 20, 50, 25])[0]
        ouv = datetime.combine(jour_aleatoire(DEBUT_PERIODE, DATE_ARRETE - timedelta(days=6)),
                               datetime.min.time()) + timedelta(hours=rnd.randint(7, 18))
        duree = sla[prio] * rnd.uniform(0.2, 0.95)
        if rnd.random() < 0.12:
            duree = sla[prio] * rnd.uniform(1.3, 4)   # Anomalie 7 : dépassement du SLA
        incs.append([f"INC-2026-{i:04d}", rnd.choice(applis), prio,
                     ouv.isoformat(sep=" ", timespec="minutes"),
                     (ouv + timedelta(hours=duree)).isoformat(sep=" ", timespec="minutes")])
    cx.executemany("INSERT INTO incidents VALUES (?,?,?,?,?)", incs)

    # ---------- Sauvegardes ----------
    sauv = []
    sid = 0
    for systeme in ["CORE_BANKING", "COMPTABILITE", "MESSAGERIE"]:
        j = DEBUT_PERIODE
        while j <= DATE_ARRETE:
            sid += 1
            statut = "echec" if rnd.random() < 0.025 else "succes"
            test = 1 if j.day == 1 else 0      # test de restauration mensuel
            sauv.append([sid, j.isoformat(), systeme, statut, test])
            j += timedelta(days=1)
    # Anomalie 8b : tests de restauration non réalisés sur certains mois
    for s in sauv:
        if s[2] == "CORE_BANKING" and s[1][:7] in ("2026-08", "2026-10") and s[4] == 1:
            s[4] = 0
    cx.executemany("INSERT INTO sauvegardes VALUES (?,?,?,?,?)", sauv)

    # ---------- Virements ----------
    saisisseurs = [c[1] for c in comptes if c[4] == "SAISIE_VIREMENT" and c[9] == 1]
    valideurs = [c[1] for c in comptes if c[4] == "VALIDATION_VIREMENT" and c[9] == 1]
    trx = []
    for i in range(1, 2401):
        j = jour_aleatoire(DEBUT_PERIODE, DATE_ARRETE)
        while j.weekday() >= 5:
            j = jour_aleatoire(DEBUT_PERIODE, DATE_ARRETE)
        dh = datetime.combine(j, datetime.min.time()) + timedelta(
            hours=rnd.randint(8, 16), minutes=rnd.randint(0, 59))
        montant = int(rnd.lognormvariate(14.2, 1.1)) // 1000 * 1000
        s = rnd.choice(saisisseurs)
        v = rnd.choice([x for x in valideurs if x != s])
        trx.append([f"VIR-{i:05d}", f"CI{rnd.randint(10**9, 10**10 - 1)}", montant,
                    dh.isoformat(sep=" ", timespec="minutes"), s, v])
    # Anomalie 9 : virements validés par la personne qui les a saisis
    cumulards = {c[1] for c in comptes if c[4] == "VALIDATION_VIREMENT"} & set(saisisseurs)
    for t in rnd.sample(trx, 7):
        u = rnd.choice(sorted(cumulards))
        t[4] = t[5] = u
    # Anomalie 10 : gros virements hors heures ouvrées (nuit ou week-end)
    for t in rnd.sample(trx, 6):
        j = date.fromisoformat(t[3][:10])
        if rnd.random() < 0.5:
            j = j + timedelta(days=(5 - j.weekday()))      # samedi
            h = rnd.randint(10, 15)
        else:
            h = rnd.choice([22, 23, 2, 4])
        t[3] = f"{j.isoformat()} {h:02d}:{rnd.randint(0, 59):02d}"
        t[2] = rnd.randint(60, 250) * 1_000_000
    cx.executemany("INSERT INTO transactions VALUES (?,?,?,?,?,?)", trx)


if __name__ == "__main__":
    BASE.parent.mkdir(exist_ok=True)
    if BASE.exists():
        BASE.unlink()
    with sqlite3.connect(BASE) as cx:
        creer_schema(cx)
        generer(cx)
        for t in ["employes", "comptes_si", "changements", "incidents", "sauvegardes", "transactions"]:
            print(f"{t:<14} {cx.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>6} lignes")
    print(f"Base créée : {BASE.relative_to(RACINE)}")
