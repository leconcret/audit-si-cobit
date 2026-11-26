-- ID: T06
-- TITRE: Changements standards mis en production sans test préalable
-- COBIT: BAI07.05 Effectuer les tests d'acceptation
-- ISO27001: A.8.29 Tests de sécurité en développement et en recette ; A.8.31 Séparation des environnements
-- ITIL: Habilitation des changements ; Gestion des mises en production
-- RISQUE: R06
-- POPULATION: SELECT COUNT(*) FROM changements WHERE urgence = 0
-- Critère : hors procédure d'urgence documentée, aucun changement ne passe en production sans test.
SELECT ref, application, description, date_mise_en_prod, demandeur
FROM changements
WHERE teste = 0 AND urgence = 0
ORDER BY date_mise_en_prod;
