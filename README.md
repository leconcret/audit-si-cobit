# Audit des systèmes d'information selon COBIT 2019 – Banque fictive

Mission complète d'**audit informatique par les risques** menée sur une banque fictive, la
*Banque Fictive de la Lagune (BFL)*. Le projet couvre tout le cycle d'une mission d'audit interne SI,
de la cartographie des risques au suivi des recommandations. Les contrôles sont rattachés à
**COBIT 2019**, **ISO/IEC 27001:2022** et **ITIL 4**, et testés en **SQL sur 100 % des populations**.

> ⚠️ Projet pédagogique. La BFL n'existe pas, et toutes les données sont **synthétiques**,
> générées par script avec des anomalies injectées volontairement.

## Ce que le projet démontre

| Compétence | Où la voir |
|---|---|
| Approche d'audit par les risques | [`docs/methodologie.md`](docs/methodologie.md) et [`docs/cartographie_risques.csv`](docs/cartographie_risques.csv) |
| Rattachement des contrôles à COBIT 2019, ISO 27001 et ITIL 4 | [`docs/matrice_controles.csv`](docs/matrice_controles.csv) |
| Tests d'audit automatisés en SQL (audit assisté par ordinateur) | [`sql/`](sql) : 11 tests documentés |
| Analyse de données et détection d'anomalies | [`rapport/exceptions/`](rapport/exceptions) |
| Rédaction d'un rapport d'audit, avec constats, risques, recommandations et KRI | [`rapport/rapport_audit.md`](rapport/rapport_audit.md) |
| Automatisation en Python (audit continu rejouable) | [`src/executer_audit.py`](src/executer_audit.py) |

## Résultats de la mission

11 contrôles ont été testés : **3 constats critiques, 7 élevés et 1 contrôle conforme**.

| Test | Contrôle testé | Population | Exceptions | Criticité |
|---|---|---:|---:|---|
| T01 | Comptes d'employés sortis restés actifs | 18 | 5 | 🔴 Critique |
| T02 | Comptes à privilèges sans MFA | 15 | 3 | 🔴 Critique |
| T10 | Virements ≥ 50 M FCFA hors heures ouvrées | 8 | 6 | 🔴 Critique |
| T03 | Comptes dormants (> 90 jours) toujours actifs | 194 | 12 | 🟠 Élevé |
| T05 | Changements sans approbation indépendante | 84 | 8 | 🟠 Élevé |
| T06 | Changements mis en production sans test | 77 | 6 | 🟠 Élevé |
| T07 | Incidents résolus hors SLA | 160 | 16 | 🟠 Élevé |
| T04 | Cumul de rôles incompatibles | 97 | 4 | 🟠 Élevé |
| T08 | Sauvegardes en échec et tests de restauration manquants | 546 | 13 | 🟠 Élevé |
| T09 | Virements validés par leur propre saisisseur | 2 400 | 7 | 🟠 Élevé |
| T11 | Comptes partagés entre plusieurs employés | 102 | 0 | 🟢 Faible |

![Cartographie des risques](rapport/cartographie_risques.png)

## Référentiels mobilisés

| Domaine | COBIT 2019 | ISO/IEC 27001:2022 | ITIL 4 |
|---|---|---|---|
| Gestion des accès (T01–T04, T11) | DSS05.04, DSS06.03 | A.5.3, A.5.16, A.5.18, A.6.5, A.8.2, A.8.5 | Gestion des accès |
| Gestion des changements (T05–T06) | BAI06.01, BAI07.05 | A.8.29, A.8.31, A.8.32 | Habilitation des changements |
| Incidents et continuité (T07–T08) | DSS02.05, DSS04.07 | A.5.26, A.8.13 | Gestion des incidents, continuité |
| Contrôles applicatifs métier (T09–T10) | DSS06.02, MEA02.01 | A.5.3, A.8.16 | Gestion des évènements |

## Structure

```
audit-si-cobit/
├── src/
│   ├── generer_donnees.py    # crée la base SQLite de la banque fictive (anomalies incluses)
│   └── executer_audit.py     # exécute les tests, évalue les risques, produit le rapport
├── sql/                      # un fichier par test : métadonnées COBIT/ISO/ITIL + requête
├── data/banque_fictive.db    # employés, comptes, changements, incidents, sauvegardes, virements
├── docs/
│   ├── methodologie.md       # démarche, programme de travail, échelle de cotation
│   ├── cartographie_risques.csv
│   └── matrice_controles.csv
└── rapport/
    ├── rapport_audit.html / .md
    ├── synthese_constats.csv
    ├── cartographie_risques.png
    └── exceptions/Txx.csv    # détail des anomalies, test par test
```

## Exécution

```bash
pip install -r requirements.txt
python src/generer_donnees.py    # (re)crée la base de données
python src/executer_audit.py     # exécute les 11 tests et génère le rapport
```

Les requêtes SQL sont écrites en SQL standard (jointures, agrégats, `UNION`, `HAVING`). Elles
s'adaptent facilement à Oracle ou SQL Server, en remplaçant seulement les fonctions de date.

## Auteur

**ANON AMONCOU DIOM Sébastien** : 15 ans de responsabilité de services informatiques,
Master Bases de Données et Génie Logiciel (Université Félix Houphouët-Boigny).
GitHub : [github.com/leconcret](https://github.com/leconcret)
