"""Convert an fmb-validation inventory to a new local file. Never execute SQL."""
import argparse
import csv
import io
import json
from pathlib import Path
import sys


def cell(value):
    value = str(value or '')
    return "'" + value if value.lstrip().startswith(('=', '+', '-', '@')) or value.startswith(('\t','\r','\n')) else value


def render(report, fmt):
    if not isinstance(report, dict) or not isinstance(report.get('module'), str) or not report['module']:
        raise ValueError('module missing')
    objects = report.get('objects')
    if not isinstance(objects, list) or not objects:
        raise ValueError('empty inventory')
    for obj in objects:
        if (not isinstance(obj, dict) or not isinstance(obj.get('attributes'), dict)
                or not all(isinstance(obj.get(k), str) for k in ('type', 'path'))):
            raise ValueError('invalid object')
    body = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    if fmt in ('json', 'yaml'):
        # JSON is a valid YAML 1.2 flow document.
        return body + '\n'
    if fmt == 'csv':
        stream = io.StringIO(newline='')
        writer = csv.writer(stream, quoting=csv.QUOTE_ALL)
        writer.writerow(['module', 'path', 'type', 'name', 'attributes_json', 'text'])
        for obj in objects:
            writer.writerow([cell(report['module']), cell(obj['path']), cell(obj['type']),
                             cell(obj.get('name')), json.dumps(obj['attributes'], ensure_ascii=False),
                             cell(obj.get('text'))])
        return stream.getvalue()
    # Hex keeps untrusted strings out of SQL syntax and SQLcl substitution.
    data = body.encode('utf-8').hex()
    lines = ['-- Oracle, table FORM_METADATA(PAYLOAD BLOB). No COMMIT.',
             'declare', '  b blob;', '  r raw(2000);', 'begin',
             '  insert into form_metadata(payload) values (empty_blob()) returning payload into b;']
    for i in range(0, len(data), 2000):
        lines += [f"  r := hextoraw('{data[i:i+2000]}');",
                  '  dbms_lob.writeappend(b, utl_raw.length(r), r);']
    return '\n'.join(lines + ['end;', '/', ''])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    fmt = args.out.suffix.lower().lstrip('.')
    if fmt not in ('json', 'yaml', 'csv', 'sql'):
        parser.error('expected .json, .yaml, .csv or .sql')
    try:
        if args.inventory.resolve() == args.out.resolve():
            raise ValueError('source and output coincide')
        output = render(json.loads(args.inventory.read_text(encoding='utf-8')), fmt)
        with args.out.open('x', encoding='utf-8', newline='') as stream:
            stream.write(output)
    except (OSError, ValueError, RecursionError) as error:
        print(f'FAIL: {error}', file=sys.stderr)
        return 1
    print('OK', fmt)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
