-- ID: T04
-- TITRE: Cumul de rôles incompatibles (séparation des tâches)
-- COBIT: DSS06.03 Gérer les rôles, les responsabilités, les droits d'accès et les niveaux d'autorité
-- ISO27001: A.5.3 Séparation des tâches
-- ITIL: Gestion des accès
-- RISQUE: R04
-- POPULATION: SELECT COUNT(DISTINCT login) FROM comptes_si WHERE actif = 1
-- Critère : aucun utilisateur ne doit détenir simultanément deux rôles déclarés incompatibles.
SELECT a.login, e.nom, e.poste, r.role_a, r.role_b, r.risque
FROM roles_incompatibles r
JOIN comptes_si a ON a.role = r.role_a AND a.actif = 1
JOIN comptes_si b ON b.role = r.role_b AND b.actif = 1 AND b.login = a.login
JOIN employes e ON e.matricule = a.matricule;
