# Rapport d'audit des systèmes d'information – Banque Fictive de la Lagune (BFL)

*Mission pédagogique sur données synthétiques – période auditée : 18 mai au 15 novembre 2026*

## Synthèse

11 contrôles testés sur 100 % des populations. Constats : **3 critique**, **7 élevé**, **1 faible**.

| Test | Contrôle | Population | Exceptions | Criticité |
|---|---|---:|---:|---|
| T01 | Comptes informatiques d'employés sortis restés actifs | 18 | 5 | Critique |
| T02 | Comptes à privilèges sans authentification forte (MFA) | 15 | 3 | Critique |
| T10 | Virements importants (≥ 50 M FCFA) exécutés hors heures ouvrées | 8 | 6 | Critique |
| T03 | Comptes dormants (plus de 90 jours sans connexion) toujours actifs | 194 | 12 | Élevé |
| T05 | Changements mis en production sans approbation indépendante | 84 | 8 | Élevé |
| T06 | Changements standards mis en production sans test préalable | 77 | 6 | Élevé |
| T07 | Incidents résolus au-delà du délai contractuel (SLA) | 160 | 16 | Élevé |
| T04 | Cumul de rôles incompatibles (séparation des tâches) | 97 | 4 | Élevé |
| T08 | Sauvegardes en échec et tests de restauration mensuels manquants | 546 | 13 | Élevé |
| T09 | Virements validés par la personne qui les a saisis (absence de double contrôle) | 2400 | 7 | Élevé |
| T11 | Comptes génériques ou partagés entre plusieurs employés | 102 | 0 | Faible |

![Cartographie des risques](cartographie_risques.png)

## Constats et recommandations

### T01 – Comptes informatiques d'employés sortis restés actifs (Critique)

- **Référentiels** : COBIT DSS05.04 Gérer l'identité et l'accès logique · ISO 27001 A.5.18 Droits d'accès ; A.6.5 Responsabilités après la fin de l'emploi · ITIL Gestion des accès
- **Critère** : tout compte d'un employé sorti doit être désactivé au plus tard le jour du départ.
- **Constat** : 5 exception(s) sur 18 (27,8 %).
- **Risque** : Un ancien employé conserve un accès au SI et peut consulter ou modifier des données bancaires
- **Recommandation** : Automatiser la désactivation des comptes à partir du fichier des départs RH (au plus tard J0) et désactiver immédiatement les comptes identifiés ; analyser la connexion postérieure au départ
- **Responsable** : DRH / DSI · **Indicateur de suivi** : Nombre de comptes actifs d'employés sortis (cible : 0)
- Détail : `rapport/exceptions/T01.csv`

### T02 – Comptes à privilèges sans authentification forte (MFA) (Critique)

- **Référentiels** : COBIT DSS05.04 Gérer l'identité et l'accès logique · ISO 27001 A.8.2 Droits d'accès privilégiés ; A.8.5 Authentification sécurisée · ITIL Gestion de la sécurité de l'information
- **Critère** : tout compte administrateur actif doit être protégé par une authentification multifacteur.
- **Constat** : 3 exception(s) sur 15 (20,0 %).
- **Risque** : Prise de contrôle d'un compte administrateur par vol de mot de passe
- **Recommandation** : Imposer la MFA sur 100 % des comptes à privilèges et bloquer techniquement la connexion sans MFA
- **Responsable** : RSSI · **Indicateur de suivi** : % de comptes privilégiés sous MFA (cible : 100 %)
- Détail : `rapport/exceptions/T02.csv`

### T10 – Virements importants (≥ 50 M FCFA) exécutés hors heures ouvrées (Critique)

- **Référentiels** : COBIT DSS06.02 Contrôler le traitement des informations ; MEA02.01 Surveiller le contrôle interne · ISO 27001 A.8.16 Activités de surveillance · ITIL Gestion des évènements
- **Critère** : les opérations de montant élevé hors 7 h–19 h ou le week-end doivent être justifiées.
- **Constat** : 6 exception(s) sur 8 (75,0 %).
- **Risque** : Opération frauduleuse réalisée en dehors de toute supervision
- **Recommandation** : Mettre en place une alerte en temps réel sur les virements importants hors heures ouvrées et une justification systématique
- **Responsable** : Direction des opérations / Conformité · **Indicateur de suivi** : Nombre de virements ≥ 50 M FCFA hors heures non justifiés (cible : 0)
- Détail : `rapport/exceptions/T10.csv`

### T03 – Comptes dormants (plus de 90 jours sans connexion) toujours actifs (Élevé)

- **Référentiels** : COBIT DSS05.04 Gérer l'identité et l'accès logique · ISO 27001 A.5.18 Droits d'accès (revue périodique) · ITIL Gestion des accès
- **Critère** : un compte inutilisé depuis plus de 90 jours doit être désactivé ou justifié.
- **Constat** : 12 exception(s) sur 194 (6,2 %).
- **Risque** : Comptes inutilisés exploitables par un attaquant sans que personne ne le remarque
- **Recommandation** : Mettre en place une revue trimestrielle des accès et une désactivation automatique au-delà de 90 jours d'inactivité
- **Responsable** : DSI · **Indicateur de suivi** : Nombre de comptes dormants > 90 j (cible : 0)
- Détail : `rapport/exceptions/T03.csv`

### T05 – Changements mis en production sans approbation indépendante (Élevé)

- **Référentiels** : COBIT BAI06.01 Évaluer, prioriser et autoriser les demandes de changement · ISO 27001 A.8.32 Gestion des changements · ITIL Habilitation des changements (Change Enablement)
- **Critère** : chaque changement doit être approuvé par une personne différente du demandeur.
- **Constat** : 8 exception(s) sur 84 (9,5 %).
- **Risque** : Changement non autorisé ou malveillant introduit en production
- **Recommandation** : Bloquer techniquement la mise en production sans approbation d'un tiers ; revue mensuelle des changements par le comité des changements (CAB)
- **Responsable** : DSI (CAB) · **Indicateur de suivi** : % de changements approuvés par un tiers (cible : 100 %)
- Détail : `rapport/exceptions/T05.csv`

### T06 – Changements standards mis en production sans test préalable (Élevé)

- **Référentiels** : COBIT BAI07.05 Effectuer les tests d'acceptation · ISO 27001 A.8.29 Tests de sécurité en développement et en recette ; A.8.31 Séparation des environnements · ITIL Habilitation des changements ; Gestion des mises en production
- **Critère** : hors procédure d'urgence documentée, aucun changement ne passe en production sans test.
- **Constat** : 6 exception(s) sur 77 (7,8 %).
- **Risque** : Interruption de service ou faille introduite par un changement non testé
- **Recommandation** : Exiger une preuve de test (procès-verbal de recette) avant toute mise en production hors urgence
- **Responsable** : DSI · **Indicateur de suivi** : % de changements testés (cible : 100 %)
- Détail : `rapport/exceptions/T06.csv`

### T07 – Incidents résolus au-delà du délai contractuel (SLA) (Élevé)

- **Référentiels** : COBIT DSS02.05 Résoudre et rétablir après incident · ISO 27001 A.5.26 Réponse aux incidents de sécurité de l'information · ITIL Gestion des incidents ; Gestion des niveaux de service
- **Critère** : délai de résolution ≤ SLA de la priorité (P1 4 h, P2 8 h, P3 72 h, P4 120 h).
- **Constat** : 16 exception(s) sur 160 (10,0 %).
- **Risque** : Indisponibilité prolongée des services bancaires et insatisfaction des clients
- **Recommandation** : Suivre les SLA en temps réel, mettre en place une escalade automatique et analyser les causes des dépassements (gestion des problèmes)
- **Responsable** : DSI (support) · **Indicateur de suivi** : % d'incidents résolus dans le SLA (cible ≥ 95 %)
- Détail : `rapport/exceptions/T07.csv`

### T04 – Cumul de rôles incompatibles (séparation des tâches) (Élevé)

- **Référentiels** : COBIT DSS06.03 Gérer les rôles, les responsabilités, les droits d'accès et les niveaux d'autorité · ISO 27001 A.5.3 Séparation des tâches · ITIL Gestion des accès
- **Critère** : aucun utilisateur ne doit détenir simultanément deux rôles déclarés incompatibles.
- **Constat** : 4 exception(s) sur 97 (4,1 %).
- **Risque** : Fraude interne rendue possible par le cumul de rôles incompatibles
- **Recommandation** : Retirer les rôles en conflit, formaliser la matrice de séparation des tâches et la contrôler à chaque attribution de droits
- **Responsable** : Directions métiers / DSI · **Indicateur de suivi** : Nombre de conflits de séparation des tâches (cible : 0)
- Détail : `rapport/exceptions/T04.csv`

### T08 – Sauvegardes en échec et tests de restauration mensuels manquants (Élevé)

- **Référentiels** : COBIT DSS04.07 Gérer les sauvegardes · ISO 27001 A.8.13 Sauvegarde des informations · ITIL Gestion de la continuité des services
- **Critère** : 100 % des sauvegardes réussies (ou relancées) et un test de restauration réussi chaque mois et par système.
- **Constat** : 13 exception(s) sur 546 (2,4 %).
- **Risque** : Perte de données ou impossibilité de restaurer le système central après un sinistre
- **Recommandation** : Relancer et tracer chaque sauvegarde en échec ; rendre obligatoire un test de restauration mensuel documenté par système
- **Responsable** : DSI (production) · **Indicateur de suivi** : Nombre de mois sans test de restauration (cible : 0)
- Détail : `rapport/exceptions/T08.csv`

### T09 – Virements validés par la personne qui les a saisis (absence de double contrôle) (Élevé)

- **Référentiels** : COBIT DSS06.02 Contrôler le traitement des informations · ISO 27001 A.5.3 Séparation des tâches · ITIL —
- **Critère** : principe des « quatre yeux » : saisisseur ≠ valideur pour chaque virement.
- **Constat** : 7 exception(s) sur 2400 (0,3 %).
- **Risque** : Virement frauduleux exécuté sans double contrôle
- **Recommandation** : Bloquer dans le système central la validation d'un virement par son propre saisisseur ; analyser les virements identifiés
- **Responsable** : Direction des opérations · **Indicateur de suivi** : Nombre de virements saisis et validés par la même personne (cible : 0)
- Détail : `rapport/exceptions/T09.csv`

### T11 – Comptes génériques ou partagés entre plusieurs employés (Faible)

- **Référentiels** : COBIT DSS05.04 Gérer l'identité et l'accès logique · ISO 27001 A.5.16 Gestion des identités · ITIL Gestion des accès
- **Critère** : chaque identifiant est rattaché à un seul employé, pour garantir la traçabilité des actions.
- **Constat** : 0 exception(s) sur 102 (0,0 %).
- **Risque** : Actions impossibles à attribuer à une personne en cas de fraude ou d'erreur
- **Recommandation** : Maintenir l'interdiction des comptes partagés et la contrôler à chaque revue des accès
- **Responsable** : DSI · **Indicateur de suivi** : Nombre de comptes partagés (cible : 0)
- Détail : `rapport/exceptions/T11.csv`
