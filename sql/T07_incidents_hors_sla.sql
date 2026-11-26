-- ID: T07
-- TITRE: Incidents résolus au-delà du délai contractuel (SLA)
-- COBIT: DSS02.05 Résoudre et rétablir après incident
-- ISO27001: A.5.26 Réponse aux incidents de sécurité de l'information
-- ITIL: Gestion des incidents ; Gestion des niveaux de service
-- RISQUE: R07
-- POPULATION: SELECT COUNT(*) FROM incidents
-- Critère : délai de résolution ≤ SLA de la priorité (P1 4 h, P2 8 h, P3 72 h, P4 120 h).
SELECT i.ref, i.application, i.priorite, i.date_ouverture, i.date_resolution,
       s.delai_heures AS sla_heures,
       ROUND((julianday(i.date_resolution) - julianday(i.date_ouverture)) * 24, 1) AS duree_heures
FROM incidents i
JOIN sla_incidents s USING (priorite)
WHERE (julianday(i.date_resolution) - julianday(i.date_ouverture)) * 24 > s.delai_heures
ORDER BY i.priorite, duree_heures DESC;
