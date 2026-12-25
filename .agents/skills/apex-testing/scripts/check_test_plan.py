#!/usr/bin/env python3
"""Reject test plans that lack a declared test target, use DDL, or contain credentials."""
import json
from pathlib import Path
import re
import sys

AREAS = {'acces', 'donnees', 'crud', 'lov', 'navigation', 'erreur', 'securite'}
TARGET_FIELDS = ('workspace', 'schema', 'app_id', 'authorized_by')
MARKER = re.compile(r'^[A-Za-z0-9-]{8,40}$')
DDL = re.compile(r'\b(CREATE|ALTER|DROP|TRUNCATE|GRANT|REVOKE)\b|CREATE\s+USER', re.I)
WRITE = re.compile(r'\b(DELETE|UPDATE|INSERT|MERGE)\b', re.I)
SECRET_KEY = re.compile(r'pass(word)?|mot_de_passe|secret|token|pwd', re.I)
SECRET_VALUE = re.compile(r'(?i)(pass(word)?|pwd|secret|token)\s*[=:/]\s*\S+|\w+/\S+@\S+')


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)


def provided(value):
    return isinstance(value, str) and bool(value.strip()) and not value.strip().startswith('A_RENSEIGNER')


def check(plan):
    if not isinstance(plan, dict):
        return ['le plan doit être un objet JSON']
    errors = []
    target = plan.get('target') if isinstance(plan.get('target'), dict) else {}
    if target.get('environment') != 'test':
        errors.append('target.environment doit valoir "test"')
    if target.get('is_production') is not False:
        errors.append('target.is_production doit valoir false')
    for field in TARGET_FIELDS:
        value = target.get(field)
        if field == 'app_id':
            if not ((type(value) is int and value > 0) or
                    (isinstance(value, str) and re.fullmatch(r'0*[1-9][0-9]*', value))):
                errors.append('target.app_id doit être un entier positif')
            continue
        if not provided(value):
            errors.append(f'target.{field} non renseigné')
    marker = plan.get('marker') if isinstance(plan.get('marker'), str) else ''
    campaign = None
    if not MARKER.fullmatch(marker) or marker.startswith('A_RENSEIGNER'):
        errors.append('marker absent ou invalide (8 à 40 caractères alphanumériques ou tirets)')
    else:
        campaign = re.compile(r'(?<![\w-])' + re.escape(marker) + r'(?![\w-])')
    cases = plan.get('cases')
    if not isinstance(cases, list) or not cases:
        errors.append('cases doit être une liste non vide')
        cases = []
    ids = [c['id'].strip() for c in cases if isinstance(c, dict) and provided(c.get('id'))]
    if len(ids) != len(set(ids)):
        errors.append('identifiants de cas en double')
    covered = {c['area'] for c in cases if isinstance(c, dict) and isinstance(c.get('area'), str)}
    for area in sorted(AREAS - covered):
        errors.append(f'domaine manquant : {area}')
    for index, case in enumerate(cases, 1):
        if not isinstance(case, dict):
            errors.append('cas non objet')
            continue
        cid = f'cas {index}'
        if not provided(case.get('id')):
            errors.append('identifiant de cas manquant')
        setup = case.get('setup')
        if not isinstance(setup, list) or not setup or not all(map(provided, setup)):
            errors.append(f'{cid}: setup manquant ou invalide')
        if not provided(case.get('action')):
            errors.append(f'{cid}: action manquante')
        if not isinstance(case.get('area'), str) or case['area'] not in AREAS:
            errors.append(f'{cid}: area doit être dans {sorted(AREAS)}')
        if not provided(case.get('expected')):
            errors.append(f'{cid}: expected manquant')
        if not provided(case.get('cleanup')):
            errors.append(f'{cid}: cleanup manquant (indiquer "Aucun" si rien à nettoyer)')
        for text in [*strings(case.get('setup', [])), str(case.get('action', '')), str(case.get('cleanup', ''))]:
            if DDL.search(text):
                errors.append(f'{cid}: DDL interdit')
            if WRITE.search(text) and campaign and not campaign.search(text):
                errors.append(f'{cid}: écriture sans marqueur de campagne')
    if any(SECRET_KEY.search(key) or SECRET_VALUE.search(key) for key, _ in _pairs(plan)):
        errors.append('champ sensible : identifiant interdit dans un plan')
    for text in strings(plan):
        if SECRET_VALUE.search(text):
            errors.append('valeur ressemblant à un identifiant ou un mot de passe')
            break
    return errors


def _pairs(node):
    if isinstance(node, dict):
        for key, value in node.items():
            yield key, value
            yield from _pairs(value)
    elif isinstance(node, list):
        for item in node:
            yield from _pairs(item)


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError('clé JSON en double')
        obj[key] = value
    return obj


def main(argv):
    if len(argv) != 2:
        print('usage: check_test_plan.py <plan.json>', file=sys.stderr)
        return 2
    try:
        plan = json.loads(Path(argv[1]).read_text(encoding='utf-8'), object_pairs_hook=unique_object)
    except (OSError, ValueError) as error:
        print(f'FAIL lecture impossible: {error}', file=sys.stderr)
        return 1
    if not isinstance(plan, dict):
        print('FAIL le plan doit être un objet JSON', file=sys.stderr)
        return 1
    errors = check(plan)
    for error in errors:
        print(f'FAIL {error}', file=sys.stderr)
    if not errors:
        print(f'OK {len(plan["cases"])} cas, marqueur {plan["marker"]}')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
