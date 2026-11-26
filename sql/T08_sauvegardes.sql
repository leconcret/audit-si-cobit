-- ID: T08
-- TITRE: Sauvegardes en échec et tests de restauration mensuels manquants
-- COBIT: DSS04.07 Gérer les sauvegardes
-- ISO27001: A.8.13 Sauvegarde des informations
-- ITIL: Gestion de la continuité des services
-- RISQUE: R08
-- POPULATION: SELECT COUNT(*) FROM sauvegardes
-- Critère : 100 % des sauvegardes réussies (ou relancées) et un test de restauration réussi chaque mois et par système.
SELECT systeme, date_sauvegarde AS periode, 'Sauvegarde en échec' AS anomalie
FROM sauvegardes WHERE statut = 'echec'
UNION ALL
SELECT systeme, substr(date_sauvegarde, 1, 7) AS periode, 'Aucun test de restauration dans le mois' AS anomalie
FROM sauvegardes
GROUP BY systeme, substr(date_sauvegarde, 1, 7)
HAVING SUM(test_restauration) = 0 AND COUNT(*) >= 28
ORDER BY systeme, periode;
