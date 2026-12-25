---
name: skills-lifecycle
description: Piloter la création, la modification, les tests, la revue ou le retrait des skills Codex de migration Oracle Forms vers APEX de ce dépôt. Hors Spec Kit et traitement direct des formulaires.
---

# Cycle des skills Oracle Forms

Lire depuis la racine du dépôt `docs/skills-lifecycle.md`, la constitution et
`docs/skills-manifest.md`. Identifier le skill demandé et la phase visée.
Inspecter sa spécification, ses scénarios et ses preuves avant de reprendre le travail.

1. Pour une création, consigner le besoin et les demandes réelles dans
   `specs/skills/<nom>/spec.md`. Signaler les informations manquantes sans les inventer.
2. Suivre dans l'ordre les critères de passage du guide. Pour une correction,
   reproduire d'abord le défaut et reprendre à la phase concernée.
3. Utiliser les modèles du guide et isoler les essais dans des répertoires temporaires.
   Conserver les nouvelles preuves sous `tests/skills/<nom>/evidence/codex/`.
4. Mettre à jour le manifeste uniquement au niveau démontré. Distinguer contrôle
   local, essais Codex, revue indépendante et invocation dans une session neuve.
   Pour un retrait, documenter le motif et le retour arrière.

Rendre les chemins modifiés, les commandes et résultats, la phase atteinte et
le premier critère restant. Ne jamais déduire une approbation de sa propre revue.

## Contrôle des preuves

Pour des traces JSON de sessions Codex, relever les identifiants attendus dans les
scénarios avant de parcourir les fichiers. Depuis la racine, utiliser par exemple
`python3 .agents/skills/skills-lifecycle/scripts/check_evidence.py tests/skills/fmb-validation/evidence/codex D1 D2`
en adaptant le dossier et la liste complète des identifiants. Une anomalie impose
de vérifier la trace et son contexte. Un code zéro ne prouve ni la qualité des
réponses ni l'approbation. Examiner les déclenchements, comparer les résultats
avec les témoins et relier chaque affirmation à une preuve de la version relue.
