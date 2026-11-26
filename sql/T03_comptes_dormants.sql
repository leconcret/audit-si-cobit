-- ID: T03
-- TITRE: Comptes dormants (plus de 90 jours sans connexion) toujours actifs
-- COBIT: DSS05.04 Gérer l'identité et l'accès logique
-- ISO27001: A.5.18 Droits d'accès (revue périodique)
-- ITIL: Gestion des accès
-- RISQUE: R03
-- POPULATION: SELECT COUNT(*) FROM comptes_si c JOIN employes e USING(matricule) WHERE c.actif = 1 AND e.statut = 'actif'
-- Critère : un compte inutilisé depuis plus de 90 jours doit être désactivé ou justifié.
SELECT c.login, e.nom, e.direction, c.application, c.role, c.derniere_connexion,
       CAST(julianday('2026-11-15') - julianday(c.derniere_connexion) AS INTEGER) AS jours_inactivite
FROM comptes_si c
JOIN employes e USING (matricule)
WHERE c.actif = 1 AND e.statut = 'actif'
  AND julianday('2026-11-15') - julianday(c.derniere_connexion) > 90
ORDER BY jours_inactivite DESC;
