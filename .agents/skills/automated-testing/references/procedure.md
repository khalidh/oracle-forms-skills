# automated-testing — procédure du projet

1. Choisir le périmètre demandé. Pour les outils du dépôt, exécuter depuis la racine `python3 -m unittest discover -s tests/tooling -v`. Pour les contrats FORM2 ou FORM3, utiliser le dossier tests/form2 ou tests/form3. Vérifier que des tests ont bien été découverts. Ne pas interpréter un code zéro avec zéro test comme un succès.
2. Pour une recette cible, exiger un plan JSON validé par `apex-testing` et l'accord explicite
   pour cette exécution. Rejouer `python3 .agents/skills/apex-testing/scripts/check_test_plan.py <plan.json>`.
   Arrêter sur erreur ou divergence entre plan et cible autorisée. Conserver les preuves expurgées
   sous `tests/results/<marqueur>/` dans un dossier neuf. Ensuite, lire tests/browser/README.md et docs/migration/runbook.md. Confirmer l'incrément, les rôles et les données isolées. Sélectionner les scripts compatibles avec cet incrément. Exécuter les cas mutants séquentiellement après baseline et journal privé. Vérifier droits, CRUD, rejeu, conflits et rollback.
3. Arrêter sur dérive de cible ou échec de nettoyage. Nettoyer uniquement les fixtures identifiées par clé et marqueur. Vérifier baseline et rôles. Consigner les codes retour, cas omis et résultats individuels, y compris les échecs antérieurs. Ne jamais déduire la parité d'une suite locale.

Distinguer les vérifications exécutées des hypothèses. Pour chaque résultat annoncé,
indiquer commande ou méthode, date, périmètre et preuve. Signaler les prérequis absents.
