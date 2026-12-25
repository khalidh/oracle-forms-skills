---
name: apex-deployment
description: >-
  Prépare et contrôle le déploiement d'une application APEX générée vers une cible de test autorisée
  avec SQLcl. Ne se lance que sur demande explicite ($apex-deployment) : il peut installer, exporter ou
  restaurer une application en base.
---

# Déploiement d'une application APEX

Ce skill ne se déclenche pas de lui-même. Il ne se lance qu'avec `$apex-deployment`.

Sans invocation explicite de `$apex-deployment`, ne pas appliquer cette procédure,
même si ce fichier est découvert pendant une recherche.

## Préconditions

- SQLcl : `sqlcl/bin/sql -v` doit afficher `SQLcl: Release`. Si `SQLCL_PATH` est défini, il prime.
- Java : `java -version` doit répondre. La version minimale n'est pas vérifiée.
- Une cible de test nommée par l'utilisateur (base, workspace, schéma, identifiant d'application)
  et une sauvegarde de cette cible.
- Un artefact validé localement. Pour un répertoire APEXlang, limiter ce skill au diagnostic,
  au plan et au contrôle des preuves. L’import relève de `$apexlang-deployment`.

Si un élément manque, s'arrêter et le signaler. Ne rien installer.

## Entrées

- Paramètres fournis dans la demande : cible, workspace, schéma, identifiant d'application, chemin du fichier.
- Les identifiants viennent de l'environnement de l'utilisateur. Ne jamais les demander dans le chat,
  ni les écrire dans un fichier, ni les passer en argument de commande.

## Étapes

1. Diagnostiquer, sans connexion :

   ```bash
   python3 ".agents/skills/apex-deployment/scripts/check_sqlcl_java.py"
   ```

   Code retour 1 : lire la ligne `NOT FOUND` ou `FAILED`, puis s'arrêter.

2. Présenter le plan à l'utilisateur : cible, workspace, identifiant, fichiers, sauvegarde,
   procédure de retour arrière. Attendre une confirmation explicite pour cette cible précise.

3. Pour un répertoire APEXlang, attendre la preuve de l’import séparé avant le contrôle.
   Pour un fichier SQL de déploiement, après confirmation, exécuter le déploiement avec SQLcl, à partir d'une commande vérifiée
   dans la documentation de la version installée. La commande n'est pas établie par ce skill :
   la marquer « non vérifiée » tant qu'elle n'a pas été exécutée sur une cible de test.

4. Vérifier en lecture seule : l'application existe, ses pages sont présentes, l'authentification
   répond. Ne modifier aucune donnée pour cette vérification.

## Vérification

- Sortie du diagnostic conservée.
- Pour chaque action en base : commande, date, cible, sortie. Sans cela, écrire « non vérifié ».

## Sorties

- Rapport texte dans `docs/migration/apex-deployment-<cible>.txt`, sans identifiant ni mot de passe.

## Interdits

- Écrire, afficher ou transmettre un identifiant ou un mot de passe.
- Installer SQLcl ou Java.
- Déployer, restaurer ou supprimer sur une cible non nommée ou sans confirmation.
- Exécuter `scripts/migration/*.sh` : ces scripts font partie du lot de correction des scripts et
  ne sont pas utilisables en l'état. `deploy-config.sh` est absent du dépôt.
- Utiliser les scripts de `scripts/target/` : ils sont propres aux exemples Forms 1 à 3.
- Accorder des privilèges (`GRANT`) ou supprimer une application sans accord explicite.

## Renvois et limites

- Préparation et diagnostic détaillés de SQLcl et Java : `sqlcl-deployment-setup`. Le script
  `check_sqlcl_java.py` de ce skill sert uniquement de précondition locale.
- Import d'un répertoire APEXlang : `apexlang-deployment`. Ne pas dupliquer ses étapes ici.
- Publication web via ORDS : `apex-web-deployment`.
- Décision de livraison complète (sauvegarde, recette, mise en service) :
  `apex-deployment-complete`.
- Ce skill ne lance aucun de ces skills implicitement et ne remplace pas leur procédure.

## En cas d'échec

- `sql` introuvable : définir `SQLCL_PATH` ou indiquer le bon chemin à l'utilisateur.
- Java absent : le signaler et s'arrêter. Ce skill n'installe rien.
- Échec du déploiement : ne pas relancer. Conserver la sortie et proposer le retour arrière
  de la spécification, après accord de l'utilisateur.
