# apexlang-deployment — procédure du projet

1. Identifier répertoire, version, application, workspace et schéma. Vérifier l'intégrité du manifeste, l'alias et la propriété de l'identifiant, ainsi que l'export de secours compatible. Sans ces éléments, retourner la liste des blocages avant toute connexion.
2. Lire docs/migration/runbook.md et scripts/target/install_formN.py pour l'incrément demandé. Ces installateurs sont spécifiques aux cibles et états initiaux du dépôt. Ne jamais substituer un numéro au hasard, rejouer un import historique ou contourner une garde.
3. En session SQLcl sans connexion, valider le répertoire avec apex validate -input. Vérifier le code et le message de succès. Sur cible autorisée seulement, utiliser l'installateur revu correspondant exactement à l'état constaté. Capturer les erreurs Oracle même si le processus retourne zéro.
4. Relire les métadonnées de l'application importée, objets invalides, version et pages. En cas d'échec, comparer à l'état initial, documenter la restauration du snapshot natif et des dépendances de schéma séparément. Un ROLLBACK SQL ne restaure pas un import APEX.

Distinguer les vérifications exécutées des hypothèses. Pour chaque résultat annoncé,
indiquer commande ou méthode, date, périmètre et preuve. Signaler les prérequis absents.
