-- ID: T10
-- TITRE: Virements importants (≥ 50 M FCFA) exécutés hors heures ouvrées
-- COBIT: DSS06.02 Contrôler le traitement des informations ; MEA02.01 Surveiller le contrôle interne
-- ISO27001: A.8.16 Activités de surveillance
-- ITIL: Gestion des évènements
-- RISQUE: R10
-- POPULATION: SELECT COUNT(*) FROM transactions WHERE montant_fcfa >= 50000000
-- Critère : les opérations de montant élevé hors 7 h–19 h ou le week-end doivent être justifiées.
SELECT ref, compte_client, montant_fcfa, date_heure,
       CASE strftime('%w', date_heure) WHEN '0' THEN 'dimanche' WHEN '6' THEN 'samedi'
            ELSE 'nuit' END AS moment,
       saisi_par, valide_par
FROM transactions
WHERE montant_fcfa >= 50000000
  AND (strftime('%w', date_heure) IN ('0', '6')
       OR CAST(strftime('%H', date_heure) AS INTEGER) NOT BETWEEN 7 AND 18)
ORDER BY montant_fcfa DESC;
