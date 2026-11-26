-- ID: T01
-- TITRE: Comptes informatiques d'employés sortis restés actifs
-- COBIT: DSS05.04 Gérer l'identité et l'accès logique
-- ISO27001: A.5.18 Droits d'accès ; A.6.5 Responsabilités après la fin de l'emploi
-- ITIL: Gestion des accès
-- RISQUE: R01
-- POPULATION: SELECT COUNT(*) FROM comptes_si c JOIN employes e USING(matricule) WHERE e.statut = 'sorti'
-- Critère : tout compte d'un employé sorti doit être désactivé au plus tard le jour du départ.
SELECT e.matricule, e.nom, e.direction, e.date_sortie,
       c.login, c.application, c.role, c.derniere_connexion,
       CASE WHEN c.derniere_connexion > e.date_sortie
            THEN 'CONNEXION APRÈS DÉPART' ELSE '' END AS alerte
FROM comptes_si c
JOIN employes e USING (matricule)
WHERE e.statut = 'sorti' AND c.actif = 1
ORDER BY alerte DESC, e.date_sortie;
