---
name: skill-improvement-cycle
description: Conduire un cycle borné d'amélioration d'un skill à partir de preuves reproductibles, avec tests avant/après et arrêt avant toute action externe.
---

# Cycle d'amélioration

Lire la constitution, la spécification du cycle et les preuves avant d'agir.

1. Identifier le skill, l'écart et le périmètre autorisé.
2. Reproduire l'écart sans modifier de cible externe.
3. Créer ou compléter une spécification sous `specs/improvements/`.
4. Définir les tâches et la limite d'itérations.
5. Capturer le résultat avant correction.
6. Appliquer uniquement les tâches autorisées.
7. Rejouer les tests et comparer avant/après.
8. Arrêter sur régression, secret, autorisation manquante ou extension de périmètre.
9. Produire une preuve sous `tests/improvements/` et demander une revue indépendante.

## Preuve minimale

Chaque preuve doit indiquer au minimum le cycle, l'itération, le skill, la date,
la commande, la cible, le résultat, les fichiers modifiés, les tests avant/après,
les régressions éventuelles, l'approbation requise et le statut final. Utiliser
le modèle de `tests/improvements/README.md` et ne jamais y inclure de secret.

La publication, le déploiement, les écritures externes et les changements de
secrets exigent une approbation explicite immédiate. Une auto-validation ne vaut
pas revue indépendante.
