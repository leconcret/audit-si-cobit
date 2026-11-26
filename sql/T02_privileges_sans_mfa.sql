-- ID: T02
-- TITRE: Comptes à privilèges sans authentification forte (MFA)
-- COBIT: DSS05.04 Gérer l'identité et l'accès logique
-- ISO27001: A.8.2 Droits d'accès privilégiés ; A.8.5 Authentification sécurisée
-- ITIL: Gestion de la sécurité de l'information
-- RISQUE: R02
-- POPULATION: SELECT COUNT(*) FROM comptes_si WHERE privilegie = 1 AND actif = 1
-- Critère : tout compte administrateur actif doit être protégé par une authentification multifacteur.
SELECT c.login, e.nom, e.poste, c.application, c.role, c.derniere_connexion
FROM comptes_si c
JOIN employes e USING (matricule)
WHERE c.privilegie = 1 AND c.actif = 1 AND c.mfa = 0;
