-- ID: T11
-- TITRE: Comptes génériques ou partagés entre plusieurs employés
-- COBIT: DSS05.04 Gérer l'identité et l'accès logique
-- ISO27001: A.5.16 Gestion des identités
-- ITIL: Gestion des accès
-- RISQUE: R11
-- POPULATION: SELECT COUNT(DISTINCT login) FROM comptes_si
-- Critère : chaque identifiant est rattaché à un seul employé, pour garantir la traçabilité des actions.
SELECT login, COUNT(DISTINCT matricule) AS nb_employes, GROUP_CONCAT(DISTINCT matricule) AS matricules
FROM comptes_si
GROUP BY login
HAVING COUNT(DISTINCT matricule) > 1;
