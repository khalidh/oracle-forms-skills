# Cycle d'amélioration contrôlé

## Objectif

Transformer un écart reproductible d'un skill en correction traçable, testée et
réversible.

## Entrées

Une preuve, un scénario, un échec reproductible ou une demande utilisateur,
ainsi que le skill concerné et le périmètre autorisé.

## Sorties

Une spécification, un plan, des tâches, des modifications locales, les résultats
avant/après, une décision de revue et un statut démontré.

## Phases

Observation → reproduction → spécification → planification → correction → tests
→ comparaison → revue → promotion ou arrêt.

## Critères d'arrêt

Arrêter sur régression, échec de sécurité, autorisation manquante, extension de
périmètre, preuve absente ou dépassement de la limite d'itérations.

## Limites

La publication, le déploiement, les écritures externes et les changements de
secrets ne sont jamais implicites.
