---
name: apex-code-generation
description: >-
  Écrit en local les sources APEXlang d'un module Oracle Forms à partir d'un mapping Forms vers
  APEX déjà approuvé, puis les valide sans connexion. Ne pas l'utiliser pour analyser un FMB,
  importer, exporter ou déployer une application, ni pour contrôler un serveur ORDS.
---

# Générer les sources APEXlang locales

Ce skill écrit des fichiers sur disque. Il ne touche ni une base, ni un workspace APEX.

Sans invocation explicite de `$apex-code-generation`, ne pas appliquer cette procédure,
même si ce fichier est découvert pendant une recherche.

## Préconditions

- Un mapping Forms vers APEX approuvé pour le module, fourni par le responsable selon le [contrat de matrice](../../../docs/migration/contrat-mapping.md).
  Le chemin est donné par l'utilisateur. Sinon, s'arrêter.
- Une version APEXlang. Référence : `docs/migration/toolchain.json`, champ
  `oracle_skills.version_directory` (`apex/apexlang/26.2` au moment de l'écriture). Sinon, s'arrêter.
- Les skills officiels Oracle APEXlang du dépôt `oracle/skills`, commit indiqué dans
  `docs/migration/toolchain.json` : `apexlang-inventory`, `apexlang-compile`,
  `apexlang-example-applications`. Vérifier leur présence à chaque demande. S'ils sont absents, rédiger le plan et marquer toute syntaxe « non vérifiée ».
- SQLcl avec la commande `apex validate`. Vérifier sa version dans le fichier `version.txt` du
  dossier SQLcl. Ne pas l'installer ni la mettre à jour.

## Entrées

- Le nom du module Forms.
- Le chemin du mapping.
- Le dossier de destination, par défaut `apex/<module>/`.

## Étapes

1. Vérifier les préconditions. Pour chaque élément absent, le nommer et s'arrêter. Ne pas
   inventer de mapping, de version ni de syntaxe.
2. Lire le mapping. Chaque bloc, item, LOV, trigger, navigation, validation et avertissement doit avoir une décision
   (converti, manuel ou abandonné). Si une ligne reste ouverte ou si la version approuvée diffère, arrêter avant toute écriture.
3. Lire les sources existantes du dossier de destination (`application.apx`, `pages/`,
   `shared-components/`). Réutiliser leurs identifiants. Signaler tout conflit d'identifiant.
4. Écrire la syntaxe APEXlang uniquement à partir des skills officiels installés. Ne pas écrire
   d'appels PL/SQL vers les API internes d'APEX, comme `APEX_PAGE.CREATE_PAGE`.
5. Avant chaque écriture, résoudre le chemin et vérifier qu'il reste dans le dossier de
   destination. Si un fichier cible existe déjà, montrer les changements prévus et demander
   confirmation avant de le remplacer, sauf si l'utilisateur a explicitement demandé de
   régénérer ce fichier précis. Ne pas suivre de lien symbolique hors du dossier.
   Écrire ensuite les fichiers page par page, uniquement dans le dossier de destination. Relier les
   colonnes et clés aux items, les LOV à leurs valeurs de retour, les validations aux règles
   serveur, les traitements aux déclencheurs décidés dans le mapping. Lier les variables de
   liaison et traiter les conflits de mise à jour.
6. Valider sans connexion : lancer `sql -S /nolog`, puis `apex validate -input <dossier>`. Enregistrer la
   sortie complète dans un fichier `.txt` neuf dans le dossier de destination, après contrôle du chemin.
   Le succès exige trois conditions : code retour 0, présence de `Validation successful.` et
   absence de `APEXlang Compile Errors:`. SQLcl peut retourner 0 malgré des erreurs de
   compilation ; le code retour seul ne prouve rien.
7. Rendre compte : fichiers créés ou modifiés, décisions du mapping appliquées, lignes ouvertes,
   commande et sortie de validation.

## Vérification

- La sortie de `apex validate` contient `Validation successful.`, ne contient pas
  `APEXlang Compile Errors:` et la commande rend 0. Sinon, le statut n'est pas « validé ».
- Aucun fichier n'est modifié hors du dossier de destination.
- Chaque ligne du mapping a une décision ou figure dans les lignes ouvertes.

## Sorties

- Sources APEXlang locales dans le dossier de destination.
- Sortie de validation conservée.
- Liste des lignes ouvertes.

Statuts employés : « généré » et « validé localement ». Ne jamais écrire « importé »,
« déployé » ou « testé dans APEX ».

## Interdits

- Importer, exporter ou compiler sur une base. Se connecter à une base ou à un workspace.
- Modifier `sources/` (FMB, XML et SQL d'origine) ou un `apex/form*/` existant sans demande
  explicite.
- Inventer une syntaxe, une version, un identifiant d'application ou de workspace.
- Écrire un identifiant ou un mot de passe dans un fichier.
- Lancer un générateur automatique de pages. Aucun n'existe dans ce dépôt.
- Déclarer une validation réussie sur le seul code retour 0 ou sur un message de succès
  accompagné de `APEXlang Compile Errors:`.

## En cas d'échec

- Skills officiels absents : arrêter la génération, livrer le plan, marquer « non vérifié ».
- `apex validate` en échec : même si le code retour vaut 0, toute sortie contenant
  `APEXlang Compile Errors:` est un échec. Corriger l'erreur citée dans la sortie, relancer,
  et garder la sortie de l'échec initial.
- Mapping incomplet : lister les lignes ouvertes et attendre la matrice approuvée avant toute écriture.
- Retour arrière : les fichiers créés sont supprimés par l'utilisateur après accord. Rien n'est
  écrit en base.
