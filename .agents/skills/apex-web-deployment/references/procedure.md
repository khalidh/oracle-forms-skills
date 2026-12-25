# Condition de publication

Cette procédure est réservée à une demande qui invoque explicitement
`$apex-web-deployment`. Si elle est découverte pendant une recherche de fichiers,
ne pas lancer de contrôle web ou de publication. Demander la cible et
l'autorisation si une intervention est souhaitée.

# apex-web-deployment — procédure du projet

1. Obtenir URL ORDS autorisée, alias ou identifiant, workspace, environnement, règles de routage et accès attendus. Sans application importée et cible vérifiée, donner uniquement les prérequis. Ne pas substituer apex_server.py ou un mock à ORDS.
2. Établir l'état initial (route, TLS, redirections, page de connexion). Pour un changement demandé, utiliser la procédure d'exploitation approuvée de cette instance, avec copie de la configuration et restauration identifiée. Si elle manque, ne pas improviser la configuration du serveur.
3. Vérifier sur la cible autorisée l'identité de l'application, le parcours de connexion, les restrictions Reader/Editor et les erreurs serveur. Un statut HTTP 200 peut être une page d'erreur. Ne conserver ni cookies, ni identifiants de session, ni réponses métier brutes.
4. Sur régression, suspendre la publication et proposer le retour à la configuration précédente. Séparer disponibilité ORDS, accès applicatif et recette métier.

Distinguer les vérifications exécutées des hypothèses. Pour chaque résultat annoncé,
indiquer commande ou méthode, date, périmètre et preuve. Signaler les prérequis absents.
