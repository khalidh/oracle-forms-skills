---
name: forms-to-apex-migration
description: >-
  Ordonne la migration d'un module Oracle Forms vers APEX en étapes et portes de passage, et renvoie
  chaque étape au skill qui la fait. Invocation explicite uniquement, avec $forms-to-apex-migration.
  Ne génère, n'importe, ne déploie ni ne teste rien lui-même.
---

# Migration d'un module Oracle Forms vers APEX

Ce skill dit quelle étape vient ensuite, ce qui doit être vrai pour la franchir, et quel skill la
fait. Il n'exécute aucune commande technique.

Sans invocation explicite de `$forms-to-apex-migration`, ne pas appliquer cette procédure,
même si ce fichier est découvert pendant une recherche.

## Préconditions

- Un export XML `frmf2xml` par module (`<nom>_fmb.xml`). Pour un `.fmb` seul, suivre
  `docs/migration/export-forms.md`. Sans XML : s'arrêter à l'étape 0.
- Un responsable désigné pour le module et pour la cible. Sans lui : s'arrêter à l'étape 0.

## Entrées

Le module ou le dossier désigné dans la demande. Si la demande ne le précise pas, demander.

## Étapes et portes

Franchir une étape exige que toutes les conditions de la porte soient remplies. Chaque
statut utilise le vocabulaire de la constitution : généré, validé, compilé, importé, testé.

| Étape | Qui agit | Porte de passage |
|---|---|---|
| 0. Sources | Utilisateur | XML présent, empreinte `source.sha256` notée, responsable désigné |
| 1. Inventaire | `fmb-validation` | Rapport par module ; chaque avertissement examiné avec sa décision |
| 2. Documentation | `documentation-generation` | Document Markdown généré ; notes « à valider » relues |
| 3. Matrice de correspondance | Responsable | Blocs, items, LOV, triggers, navigation et validations mis en correspondance, décision pour chaque avertissement, approbation écrite |
| 4. Sources APEX locales | `apex-code-generation` | Sources générées à partir de la matrice approuvée ; validation locale exécutée et sa sortie conservée. Statut « généré », puis « validé » seulement avec sortie |
| 5. Revue | `oracle-code-review` | Aucun point bloquant ouvert sur le PL/SQL et les sources générées |
| 6. Import ou déploiement | `apex-deployment` (pilotage), `apexlang-deployment` pour un répertoire APEXlang, appels explicites séparés | Cible, sauvegarde et autorisation écrites par le responsable. Statut « importé » seulement avec sortie |
| 7. Tests | `apex-testing` (plan), puis `automated-testing` (exécution), appels explicites séparés | Plan validé et tests exécutés sur la cible autorisée ; sorties conservées. Statut « testé » seulement avec sortie |
| 8. Livraison | Responsable | Statuts consignés dans `docs/migration/<module>/suivi.md` ; écarts et « non vérifié » listés |

Le responsable produit et approuve la [matrice de correspondance](../../../docs/migration/contrat-mapping.md).
À la porte 3, consigner son chemin et la référence de l’approbation dans le suivi.
À la porte 4, transmettre ce chemin à `$apex-code-generation` sur invocation explicite.

## Règles de passage

- Une porte non franchie arrête la migration. Le signaler au responsable, ne pas avancer.
- Aucune étape n'est lancée automatiquement, même quand la précédente réussit. Demander l'accord
  avant chaque étape.
- Les étapes 6 et 7 ne se lancent qu'à la demande explicite de leur skill, avec l'accord écrit
  du responsable sur la cible.
- Un statut sans sa preuve s'écrit « non vérifié ».

## Vérification

Pour chaque module, `docs/migration/<module>/suivi.md` indique l'étape atteinte, la porte
franchie ou non, et pour chaque porte franchie la sortie du skill concerné ou sa référence.

## Sorties

- `docs/migration/<module>/suivi.md`, mis à jour à chaque porte.

## Interdits

- Générer, modifier ou valider du code à la place d'un autre skill.
- Écrire une commande de connexion, d'import, d'export ou de déploiement, ou la proposer en clair.
- Écrire, afficher ou reprendre un identifiant ou un mot de passe. Les lire depuis l'environnement.
- Déclarer une étape faite sans sa preuve.
- Reprendre les affirmations « production ready », « automatisé à 100 % » ou « trois applications
  déployées » des anciens documents : aucune n'est vérifiée dans ce dépôt.
- Supprimer ou écraser une source, un rapport ou un suivi existant.

## En cas d'échec

- Porte non franchie : rester à l'étape, décrire l'écart, attendre la décision du responsable.
- Un skill renvoyé est absent de `.agents/skills/` : le signaler ; ne pas le remplacer par une
  méthode improvisée.
- Pour un retour arrière après une étape 6 : voir le skill `apex-deployment`, pas ce skill.
