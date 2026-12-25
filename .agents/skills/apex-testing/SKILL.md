---
name: apex-testing
description: >-
  Prépare un plan de recette d'une application APEX migrée depuis Oracle Forms, et le valide. Sans exécution de la recette. Invocation explicite uniquement : $apex-testing.
---

# Plan de recette et tests d'une application APEX migrée

Sans invocation explicite de `$apex-testing`, ne pas appliquer cette procédure,
même si ce fichier est découvert pendant une recherche.

## Préconditions

- Pour un plan : aucune connexion n'est requise.
- Pour valider, renseigner la cible de test et son responsable. En leur absence,
  conserver un brouillon sans inventer les valeurs. La validation locale ne vaut pas autorisation.

## Entrées

Paramètres fournis dans la demande : chemin d'un plan JSON, ou description de la cible. Modèle : `references/plan-template.json`.
Sans plan, rédiger un brouillon à partir du modèle, avec les champs inconnus marqués `A_RENSEIGNER`,
sans connexion.

## Étapes

1. Rédiger le plan à partir du modèle : cible, marqueur unique de la campagne, cas dans les domaines
   `acces`, `donnees`, `crud`, `lov`, `navigation`, `erreur`, `securite`. Prévoir au moins un cas par domaine. Chaque cas indique sa
   préparation (`setup`, liste non vide de textes, `["Aucun"]` si aucune), son action, son résultat attendu et son nettoyage par clé et marqueur. Avant
   d'écrire le plan ou des preuves, vérifier que les chemins de sortie sont neufs; en cas de
   collision, choisir un marqueur distinct ou demander avant tout remplacement.
2. Valider le plan. Exécuter cette commande seule, sans `&&` ni variable :

   ```bash
   python3 ".agents/skills/apex-testing/scripts/check_test_plan.py" <plan.json>
   ```

   Code retour 1 : corriger le champ cité, sans contourner le contrôle.
3. Transmettre le plan et le diagnostic au responsable. Pour une exécution, orienter vers
   `$automated-testing` sans le lancer. Conserver le plan en brouillon si le contrôle échoue.

## Vérification

Le validateur doit rendre 0. Vérifier aussi la pertinence des cas, les rôles, les conflits
entre sessions, le rollback et le nettoyage. Le contrôle de structure ne suffit pas.

## Sorties

Plan JSON, commande, date, code retour et erreurs éventuelles. Indiquer « validé » ou
« brouillon » et les prérequis manquants.

## Interdits

Ne lancer aucune suite ni opération sur cible. Exclure secrets, production, DDL,
attributions de droits et mutations sans clé et marqueur.

## En cas d'échec

Corriger les champs signalés et relancer le validateur. Si une information manque,
la laisser à renseigner et indiquer le blocage.

## Renvois et limites

`test-setup` prépare les données et prérequis. `automated-testing` exécute la recette
sur demande explicite et produit le rapport.
