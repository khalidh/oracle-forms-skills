# Spécification — oracle-apexlang-validation

## Besoin

Récupérer les skills APEXlang Oracle au commit exact du projet et valider les arbres
APEXlang localement avant déploiement.

## Entrées

- `docs/migration/toolchain.json` ;
- un ou plusieurs répertoires d’application ;
- un exécutable SQLcl.

## Sorties

- skills Oracle installés au commit demandé ;
- sortie de validation par application ;
- statut local « validé » ou erreur explicite.

## Garde-fous

Ne jamais se connecter, importer, déployer, afficher des secrets ou écraser une
application existante.

## Scénarios

- commit et chemins valides ;
- skill absent au commit ;
- SQLcl absent ;
- validation réussie ;
- sortie contenant une erreur APEXlang malgré un code retour nul.
