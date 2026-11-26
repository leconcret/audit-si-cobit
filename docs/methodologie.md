# Méthodologie de la mission d'audit SI

## 1. Cadre de la mission

| Élément | Contenu |
|---|---|
| Entité auditée | Banque Fictive de la Lagune (BFL), données synthétiques |
| Période auditée | 18 mai – 15 novembre 2026 (6 mois) |
| Type de mission | Mission d'assurance, audit informatique par les risques |
| Périmètre | Gestion des accès logiques, gestion des changements, incidents, sauvegardes, contrôles applicatifs sur les virements |
| Référentiels | COBIT 2019 (objectifs de gouvernance et de management), ISO/IEC 27001:2022 annexe A, ITIL 4 |
| Technique | Tests exhaustifs assistés par ordinateur (SQL), sans échantillonnage |

## 2. Programme de travail

| Phase | Travaux | Livrable |
|---|---|---|
| 1. Planification | Prise de connaissance de l'entité, identification des processus SI critiques et des sources de données (bases d'accès, outil de tickets, journaux de sauvegarde, système central) | Lettre de mission, périmètre |
| 2. Évaluation des risques | Identification des risques par processus et cotation de l'impact (1 à 4) | `cartographie_risques.csv` |
| 3. Conception des tests | Pour chaque risque : contrôle attendu, critère, population et requête de test ; rattachement aux référentiels | `matrice_controles.csv`, `sql/` |
| 4. Exécution | Extraction des données, exécution des requêtes sur 100 % des populations, conservation des preuves | `rapport/exceptions/` |
| 5. Évaluation | Calcul du taux d'exception, cotation de la probabilité résiduelle et de la criticité | `synthese_constats.csv` |
| 6. Validation des constats | Présentation des exceptions aux responsables des entités auditées (en situation réelle : entretien contradictoire) | Constats validés |
| 7. Rapport | Constat, critère, risque, recommandation, responsable et indicateur de suivi (KRI) | `rapport_audit.html` |
| 8. Suivi | Les requêtes sont rejouées chaque trimestre pour vérifier la mise en œuvre des recommandations | Tableau de suivi |

## 3. Échelle de cotation

**Impact** (fixé lors de l'évaluation des risques) : 1 Mineur · 2 Modéré · 3 Majeur · 4 Critique.

**Probabilité résiduelle** (déduite du test) :

| Taux d'exception | Probabilité |
|---|---|
| 0 % | 1 – Rare |
| < 5 % | 2 – Possible |
| 5 à 15 % | 3 – Probable |
| ≥ 15 % | 4 – Quasi certain |

**Criticité = impact × probabilité** : ≥ 12 Critique · 8 à 11 Élevé · 4 à 7 Moyen · < 4 Faible.

## 4. Limites

- Données synthétiques : les anomalies sont injectées, et leur fréquence ne reflète aucune banque réelle.
- Le test T10 repère des opérations inhabituelles, pas des fraudes avérées. En situation réelle,
  chaque exception est d'abord analysée avec le métier avant d'être qualifiée.
- Les applications réelles, comme les systèmes bancaires centraux de type T24, ont leurs propres
  tables. Les requêtes doivent alors être adaptées au modèle de données de l'application.
