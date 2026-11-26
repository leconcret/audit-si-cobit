-- ID: T05
-- TITRE: Changements mis en production sans approbation indépendante
-- COBIT: BAI06.01 Évaluer, prioriser et autoriser les demandes de changement
-- ISO27001: A.8.32 Gestion des changements
-- ITIL: Habilitation des changements (Change Enablement)
-- RISQUE: R05
-- POPULATION: SELECT COUNT(*) FROM changements
-- Critère : chaque changement doit être approuvé par une personne différente du demandeur.
SELECT ref, application, description, date_mise_en_prod, demandeur,
       COALESCE(approbateur, '—') AS approbateur,
       CASE WHEN approbateur IS NULL THEN 'AUCUNE APPROBATION'
            ELSE 'AUTO-APPROBATION' END AS anomalie
FROM changements
WHERE approbateur IS NULL OR approbateur = demandeur
ORDER BY date_mise_en_prod;
