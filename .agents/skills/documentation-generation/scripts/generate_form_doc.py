#!/usr/bin/env python3
"""Generate a factual Markdown document for each Oracle Forms module."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'fmb-validation' / 'scripts'))
from extract_form_metadata import Rejected, analyse, collect, output_name, printable  # noqa: E402

ABSENT = '—'
MARKER = 'Document généré à partir du XML : ne pas le modifier à la main.'
# Everything else is shown: a property missed here costs noise, not information.
LAYOUT = re.compile(r'DirtyInfo|.*(Font|Color|Pattern).*|\w*[XY]Position(OnCanvas)?|CornerRadius[XY]|'
                    r'Bevel|.*(Width|Height|Offset|Margin|Spacing)')
CODE_KEYS = ('TriggerText', 'ProgramUnitText', 'Formula', 'RecordGroupQuery', 'WhereClause',
             'OrderByClause', 'JoinCondition')


def text(value):
    """Escape untrusted text for a heading or a table cell."""
    if value is None:
        return ABSENT
    value = ' '.join(str(value).split())
    if not value:
        return '(vide)'
    value = value.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return re.sub(r'([\\`*_\[\]|#$~])', r'\\\1', value)


def code(value, language='sql'):
    longest = max((len(run) for run in re.findall(r'`{3,}|~{3,}', value)), default=2)
    fence = '`' * (longest + 1)
    return [f'{fence}{language}', value.rstrip(), fence, '']


def table(headers, rows):
    lines = ['| ' + ' | '.join(headers) + ' |', '|' + '---|' * len(headers)]
    lines += ['| ' + ' | '.join(text(cell) for cell in row) + ' |' for row in rows]
    return lines + ['']


def parent_of(record):
    return record['path'].rpartition('/')[0]


def owner(path):
    """Name the parents of an object, below the module."""
    parts = [p.replace(':', ' ', 1) for p in path.split('/')]
    return ' / '.join(parts[1:] if len(parts) > 1 else parts)


def label(value):
    value = ' '.join(str(value).split())
    for char, code_point in (('#', 35), ('"', 34), ('<', 60), ('>', 62), ('`', 96)):
        value = value.replace(char, f'#{code_point};')
    return value


def diagram(objects):
    nodes, edges = {}, []

    def node(kind, name):
        return nodes.setdefault((kind, name), f'n{len(nodes)}')

    blocks = [o for o in objects if o['type'] == 'Block']
    names = {b['name'] for b in blocks}
    for block in blocks:
        source = block['attributes'].get('QueryDataSourceName')
        target = block['attributes'].get('DMLDataTargetName')
        current = node('Bloc', block['name'])
        if source:
            edges.append(f'{node("Source", source)} --> {current}')
        if target and target != source:
            edges.append(f'{current} -->|écrit| {node("Cible", target)}')
        for relation in objects:
            if relation['type'] != 'Relation' or parent_of(relation) != block['path']:
                continue
            detail = relation['attributes'].get('DetailBlock')
            if detail:
                kind = 'Bloc' if detail in names else 'Bloc absent du module'
                edges.append(f'{current} -->|relation| {node(kind, detail)}')
    if not nodes:
        return []
    lines = ['```mermaid', 'flowchart LR']
    lines += [f'  {key}["{kind} {label(name)}"]' for (kind, name), key in nodes.items()]
    return lines + [f'  {edge}' for edge in edges] + ['```', '']


def properties(record):
    found = {k: v for k, v in record['attributes'].items()
             if k != 'Name' and not LAYOUT.fullmatch(k)}
    if 'text' in record:
        found['(texte)'] = record['text']
    return found


def needs_fence(key, value):
    return bool(value) and (key in CODE_KEYS or len(value) > 200 or value != ' '.join(value.split()))


def details(objects):
    """One table per parent and object type, then the values a cell would distort."""
    groups = {}
    for record in objects:
        groups.setdefault((parent_of(record), record['type']), []).append(record)
    out = []
    for (parent, kind), records in groups.items():
        where = f' ({text(owner(parent))})' if parent else ''
        out += [f'### {text(kind)}{where}', '']
        rows = [(r, properties(r)) for r in records]
        keys = list(dict.fromkeys(k for _, found in rows for k, v in found.items()
                                  if not needs_fence(k, v)))
        fenced = [(r, k, v) for r, found in rows for k, v in found.items() if needs_fence(k, v)]
        out += table(['Nom'] + [text(k) for k in keys],
                     [[r['name']] + [found.get(k) for k in keys] for r, found in rows])
        for record, key, value in fenced:
            unit = record['attributes'].get('ProgramUnitType')
            unit = f' ({text(unit)})' if unit else ''
            out += [f'#### {text(record["name"])}{unit} : {text(key)}', '']
            out += code(value, 'sql' if key in CODE_KEYS else 'text')
    return out


def render(report):
    objects, module = report['objects'], report['module']
    form = next(o for o in objects if o['type'] == 'FormModule')
    out = [f'# Module Forms {text(module)}', '', MARKER,
           "« — » : la propriété n'est pas écrite pour cet objet dans ce XML. Sa valeur est celle",
           'par défaut ou héritée, pas forcément « non ». Les propriétés de mise en page (positions,',
           'tailles, polices, couleurs) sont omises.', '']
    out += table(['Titre', 'Version Forms', 'Menu', 'Source', 'SHA-256'], [[
        form['attributes'].get('Title'), report['forms_version'],
        form['attributes'].get('MenuModule'), Path(report['source']['file']).name,
        report['source']['sha256']]])
    out += ['## Volumes', '']
    out += table(['Type d\'objet', 'Nombre'], report['counts'].items())

    out += ['## Dépendances et points d\'attention', '']
    if report['warnings']:
        out += table(['Code', 'Message', 'Objets'],
                     [[w['code'], w['message'], ', '.join(w['objects'])] for w in report['warnings']])
    else:
        out += ["Aucun avertissement. Cela ne prouve pas l'absence de dépendance.", '']

    drawing = diagram(objects)
    if drawing:
        out += ['## Blocs, sources et relations', ''] + drawing
    return '\n'.join(out + ['## Détail des objets', ''] + details(objects))


def write(target, content, force):
    if target.is_symlink():
        raise Rejected(f'{target} is a symbolic link: not written')
    if force and target.exists():
        if not target.is_file() or target.stat().st_nlink > 1:
            raise Rejected(f'{target} is not a standalone file: not overwritten')
        header = content.split(b'\n', 3)[:3]
        with target.open('rb') as stream:
            if any(stream.readline(len(line) + 2) != line + b'\n' for line in header):
                raise Rejected(f'{target} was not generated by this script: not overwritten')
        with tempfile.TemporaryDirectory(dir=target.parent) as staging:
            pending = Path(staging) / 'document.md'
            pending.write_bytes(content)
            pending.replace(target)
    else:
        with target.open('xb') as stream:
            stream.write(content)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', nargs='+', help='Forms XML files or directories')
    parser.add_argument('--out-dir', required=True, type=Path)
    parser.add_argument('--force', action='store_true', help='overwrite generated documents')
    args = parser.parse_args(argv)

    files, problems = collect(args.inputs)
    for problem in problems:
        print(f'FAIL {printable(problem)}', file=sys.stderr)
    try:
        args.out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        print(f'FAIL cannot create output directory: {printable(str(error))}', file=sys.stderr)
        return 1

    errors = (Rejected, OSError, RecursionError, UnicodeError)
    owners = Counter()
    for path in files:
        try:
            owners[output_name(analyse(path)['module'])] += 1
        except errors:
            pass

    failed = len(problems)
    for path in files:
        try:
            report = analyse(path)
            name = output_name(report['module'])
            if owners[name] > 1:
                raise Rejected(f'duplicate module name "{report["module"]}": '
                               'document the wanted file alone')
            target = args.out_dir / (name.removesuffix('.json') + '.md')
            content = render(report).encode('utf-8')
            write(target, content, args.force)
        except FileExistsError:
            print(f'FAIL {printable(str(path))}: document already exists, use --force',
                  file=sys.stderr)
            failed += 1
        except errors as error:
            print(f'FAIL {printable(str(path))}: {printable(str(error))}', file=sys.stderr)
            failed += 1
        else:
            print(f'OK {printable(report["module"])}: {len(report["warnings"])} warnings '
                  f'-> {printable(str(target))}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
