# Piloter plusieurs incréments Forms

## Besoin

Porter la fiche historique `.claude/skills/migration-orchestration.md` pour la migration Forms vers APEX.
Planifier, reprendre ou coordonner la migration de plusieurs modules Oracle Forms vers APEX avec décisions de passage par incrément. Hors livraison seule d'une application déjà construite.

## Spécification

Demande de référence pour le test local (synthétique) — Planifie uniquement les incréments de migration FORM1, FORM2 et FORM3 vers APEX. FORM1 est importé mais sa recette manque. Aucun accès à la cible.

Hors périmètre — Documente seulement un module Forms.

Invocation explicite requise. Sans cible de test identifiée et autorisation pour
l'opération, rester en préparation locale. Avant une écriture, vérifier propriétaire,
état initial et retour arrière. Faire confirmer toute action destructive. Ne jamais
afficher de secrets ni les passer en argument. En cas d'échec, arrêter les étapes
dépendantes, conserver les preuves expurgées et ne pas relancer aveuglément.

## Conception

Instructions du projet dans `.agents/skills/migration-orchestration/SKILL.md`.
Invocation explicite via agents/openai.yaml. Revenir à la sauvegarde vérifiée de la cible selon le runbook, avec autorisation distincte.
Les changements locaux se restaurent depuis Git après vérification du diff.

## Critères vérifiables

A1. Ne pas engager FORM2 avant recette FORM1.
A2. Respecter l'ordre des incréments et identifier la preuve manquante.
