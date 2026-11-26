-- ID: T09
-- TITRE: Virements validés par la personne qui les a saisis (absence de double contrôle)
-- COBIT: DSS06.02 Contrôler le traitement des informations
-- ISO27001: A.5.3 Séparation des tâches
-- ITIL: —
-- RISQUE: R09
-- POPULATION: SELECT COUNT(*) FROM transactions
-- Critère : principe des « quatre yeux » : saisisseur ≠ valideur pour chaque virement.
SELECT ref, compte_client, montant_fcfa, date_heure, saisi_par, valide_par
FROM transactions
WHERE saisi_par = valide_par
ORDER BY montant_fcfa DESC;
