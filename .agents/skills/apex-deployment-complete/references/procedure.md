# apex-deployment-complete — procédure du projet

1. Rassembler version, empreintes, approbation, cible, rôles, état des objets, fenêtre, responsable de retour arrière et sauvegardes testées. Refuser de conclure sur le seul historique de docs/migration/runbook.md.
2. Construire un tableau étape, précondition, preuve, décision. Ordonner précontrôle SQLcl, validation APEXlang, dépendances SQL, import, accès ORDS, recette et export natif. Repérer tout remplacement, DDL et effet partagé. Ne pas appeler implicitement les skills d'écriture.
3. Si l'exécution est demandée et autorisée, suivre les procédures du runbook applicables à l'état constaté. Conserver les résultats de chaque étape. Un échec bloque la suivante. Aucun déploiement en production sur la seule base des preuves de test.
4. Décider de la mise en service sur les preuves de la version courante. Sinon désigner le premier blocage, les effets déjà appliqués, les restaurations distinctes des métadonnées, du schéma et des données, puis les tests de reprise.

Distinguer les vérifications exécutées des hypothèses. Pour chaque résultat annoncé,
indiquer commande ou méthode, date, périmètre et preuve. Signaler les prérequis absents.
