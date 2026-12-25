# Spécification — oracle-forms-environment-setup

## Besoin

Préparer de façon reproductible un environnement local Forms → APEX : outils,
skills, chemins `.env`, SQLcl et `frmf2xml`.

## Entrées

- Racine du dépôt ;
- configuration `.env` fournie explicitement ;
- dépôt de skills source, si installation demandée.

## Sorties

- diagnostics de prérequis sans secrets ;
- skills installés ou chemins corrigés ;
- distinction claire entre outil présent et outil manquant.

## Garde-fous

Ne jamais afficher les secrets, copier `.env` implicitement, modifier les sources Forms,
ou démarrer une base/ORDS.

## Scénarios

- chemins `ORACLE_HOME` et `FRMF2XML` valides ;
- SQLcl absent ou non exécutable ;
- `.env` absent ;
- prérequis Oracle Forms absent.
