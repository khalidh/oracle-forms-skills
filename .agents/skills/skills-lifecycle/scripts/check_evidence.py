"""Report trace completeness. This is not a semantic verdict or approval."""
import argparse
import json
from pathlib import Path
import re
import sys


def inspect(folder, ids):
    issues = []
    for key in ids:
        if not re.fullmatch(r'[A-Za-z0-9_-]+', key):
            issues.append(f'{key}: identifiant invalide')
            continue
        path = folder / f'{key}.json'
        if path.is_symlink() or not path.is_file():
            issues.append(f'{key}: preuve absente ou liée')
            continue
        try:
            record = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            issues.append(f'{key}: JSON illisible')
            continue
        if not isinstance(record, dict) or record.get('id') != key:
            issues.append(f'{key}: identifiant incohérent')
            continue
        if not all(record.get(field) for field in ('date', 'command', 'result')):
            issues.append(f'{key}: trace incomplète')
        if (record.get('is_error') is not False or record.get('exit_code') != 0
                or record.get('sources_unchanged') is not True):
            issues.append(f'{key}: exécution ou intégrité à revoir')
        if record.get('routing_ok') is False:
            issues.append(f'{key}: déclenchement non conforme')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('ids', nargs='+')
    args = parser.parse_args()
    issues = inspect(args.folder, args.ids)
    for issue in issues:
        print(issue, file=sys.stderr)
    print(f'{len(set(args.ids))} traces demandées, {len(issues)} anomalies. Revue du contenu requise.')
    return int(bool(issues))


if __name__ == '__main__':
    raise SystemExit(main())
