#!/usr/bin/env python3
"""Factual inventory of Oracle Forms modules exported with frmf2xml."""
import argparse
import codecs
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from xml.parsers import expat

KNOWN_TYPES = frozenset("""
Alert AttachedLibrary Block Canvas ColumnValue CompoundText Coordinate DataSourceArgument
DataSourceColumn Editor Font FormModule Graphics Item LOV LOVColumnMapping ListItemElement
MenuItemRole ModuleParameter ObjectGroup ObjectGroupChild Point ProgramUnit PropertyClass
RadioButton RecordGroup RecordGroupColumn Relation Report TabPage TextSegment Trigger
VisualAttribute Window
""".split())

INHERITANCE_ATTRIBUTES = ('ParentName', 'ParentModule', 'ParentFilename', 'SubclassObjectGroup',
                          'SubclassSubElement')

EXTERNAL_CALLS = {
    'form-navigation': r'\b(CALL_FORM|OPEN_FORM|NEW_FORM)\s*\(',
    'reports': r'\b(RUN_PRODUCT|RUN_REPORT_OBJECT)\s*\(',
    'operating-system': r'\b(HOST|CLIENT_HOST|USER_EXIT)\s*\(|\b(CLIENT_)?TEXT_IO\.',
    'files-and-images': r'\b(CLIENT_)?(GET_FILE_NAME|READ_IMAGE_FILE|WRITE_IMAGE_FILE)\b',
    'client-integration': (r'\b(WEB|(CLIENT_)?(OLE2|TOOL_ENV|WIN_API\w*)|FORMS_OLE|DDE|ORA_FFI|'
                           r'ORA_JAVA|D2KWUTIL|WEBUTIL\w*|CLIENT_IMAGE)\.'),
    'database': r'\bEXEC_SQL\.',
    'menu': r'\b(REPLACE_MENU|SHOW_MENU|FIND_MENU_ITEM)\b',
    'dynamic-record-group': r'\b(CREATE_GROUP_FROM_QUERY|POPULATE_GROUP_WITH_QUERY)\s*\(',
}

CODE_ATTRIBUTES = ('TriggerText', 'ProgramUnitText', 'Formula')
DEFAULT_MENUS = ('', 'DEFAULT', 'DEFAULT&SMARTBAR')
# Tokens that may hide an apostrophe or a call name, matched from left to right.
TOKEN = re.compile(r"""
    --[^\n]* | /\*.*?\*/
  | (?<![\w$#])[nN]?[qQ]'(?:\[.*?\]|\{.*?\}|\(.*?\)|<.*?>|(?P<mark>\S).*?(?P=mark))'
  | '(?:[^']|'')*'
  | (?P<identifier>"[^"]*")
""", re.S | re.X)


def strip_non_code(code):
    """Drop comments and string literals; keep quoted identifiers."""
    return TOKEN.sub(lambda m: m['identifier'] or ' ', code)

# frmf2xml double-encodes control characters, e.g. "&amp;#10;" for a newline.
ENCODED_CONTROL = re.compile(r'&#(x0*[9ADad]|0*(?:9|10|13));')


class Rejected(Exception):
    pass


def local(name):
    return name.rsplit('}', 1)[-1]


def decode(value):
    return ENCODED_CONTROL.sub(
        lambda m: chr(int(m[1][1:], 16) if m[1].startswith('x') else int(m[1])), value)


def to_supported_encoding(data):
    """expat cannot read multi-byte encodings such as Shift_JIS: transcode them first."""
    declared = re.match(rb'<\?xml[^>]*?encoding\s*=\s*["\']([A-Za-z0-9._-]+)["\']', data)
    if not declared:
        return data
    name = declared[1].decode('ascii')
    try:
        codec = codecs.lookup(name).name
        if codec in ('utf-8', 'utf-16', 'iso8859-1', 'ascii'):
            return data
        return data.decode(codec).replace(name, 'UTF-8', 1).encode('utf-8')
    except (LookupError, UnicodeError) as error:
        raise Rejected(f'unsupported encoding {name}: {error}') from None


def parse(data):
    if data[:2] != b'<?' and b'\x00' in data[:512] and data[:2] not in (b'\xff\xfe', b'\xfe\xff'):
        raise Rejected('binary file (FMB?): convert it first with frmf2xml')
    data = to_supported_encoding(data)

    def refuse_doctype(*_):
        raise Rejected('DTD declarations are refused')

    scanner = expat.ParserCreate()
    scanner.StartDoctypeDeclHandler = refuse_doctype
    try:
        scanner.Parse(data, True)
        return ET.fromstring(data)
    except (expat.ExpatError, ET.ParseError, LookupError, ValueError) as error:
        raise Rejected(f'invalid XML: {error}') from None


def walk(element, parents):
    kind = local(element.tag)
    attributes = {local(k): decode(v) for k, v in element.attrib.items()}
    name = attributes.get('Name')
    path = parents + [f'{kind}:{name}' if name else kind]
    record = {'type': kind, 'name': name, 'path': '/'.join(path), 'attributes': attributes}
    if element.text and element.text.strip():
        record['text'] = decode(element.text)
    yield record
    for child in element:
        yield from walk(child, path)


def code_of(record):
    a = record['attributes']
    return '\n'.join(a[k] for k in CODE_ATTRIBUTES if a.get(k))


def warnings_for(module, objects):
    found = []

    def warn(code, message, paths):
        if paths:
            found.append({'code': code, 'message': message, 'objects': paths})

    unknown = [o['path'] for o in objects if o['type'] not in KNOWN_TYPES]
    warn('unknown-type', 'Object types not recognised by this script: review manually.', unknown)
    warn('inherited', 'Subclassed objects: properties or code may live in another module.',
         [o['path'] for o in objects if any(k in o['attributes'] for k in INHERITANCE_ATTRIBUTES)])
    warn('trigger-without-code', 'No code in the XML for these triggers or program units.',
         [o['path'] for o in objects
          if o['type'] in ('Trigger', 'ProgramUnit') and not code_of(o).strip()])
    warn('attached-library', 'PLL code is not contained in the form XML.',
         [o['path'] for o in objects if o['type'] == 'AttachedLibrary'])
    menu = module['attributes'].get('MenuModule', '')
    if menu.upper() not in DEFAULT_MENUS:
        warn('menu-module', f'Custom menu module "{menu}" is not contained in the form XML.',
             [module['path']])
    code = [(o['path'], strip_non_code(code_of(o))) for o in objects]
    for category, pattern in EXTERNAL_CALLS.items():
        warn(f'external-{category}', 'Code references a feature that needs a migration decision.',
             [path for path, text in code if re.search(pattern, text, re.I)])
    if not any(o['type'] == 'Block' for o in objects):
        warn('no-block', 'The module has no data block.', [module['path']])
    return found


def analyse(path):
    data = path.read_bytes()
    root = parse(data)
    if local(root.tag) != 'Module':
        raise Rejected(f'not a Forms2XML export (root element "{local(root.tag)}")')
    modules = [child for child in root if local(child.tag) == 'FormModule']
    if len(modules) != 1:
        kinds = ', '.join(local(c.tag) for c in root) or 'none'
        raise Rejected(f'exactly one FormModule expected, found: {kinds}')
    objects = [record for child in root for record in walk(child, [])]
    module = next(o for o in objects if o['type'] == 'FormModule')
    if not module['name']:
        raise Rejected('FormModule has no Name')

    blocks = []
    for block in (o for o in objects if o['type'] == 'Block'):
        inside = [o for o in objects if o['path'].startswith(block['path'] + '/')]
        blocks.append({
            'name': block['name'],
            'data_source': block['attributes'].get('QueryDataSourceName'),
            'items': [o['name'] for o in inside if o['type'] == 'Item'],
            'triggers': sum(o['type'] == 'Trigger' for o in inside),
        })
    return {
        'module': module['name'],
        'forms_version': root.get('version'),
        'source': {'file': printable(str(path)), 'sha256': hashlib.sha256(data).hexdigest()},
        'counts': dict(sorted(Counter(o['type'] for o in objects).items())),
        'blocks': blocks,
        'warnings': warnings_for(module, objects),
        'objects': objects,
    }


def printable(text):
    """Make untrusted names safe to print and to store as UTF-8."""
    text = text.encode('utf-8', 'backslashreplace').decode('utf-8')
    return re.sub(r'[\x00-\x1f\x7f-\x9f\u2028\u2029]', '?', text)


def collect(inputs):
    """Return the files to analyse and what could not be searched."""
    files, problems = [], []

    def unreadable(error):
        problems.append(f'{error.filename}: cannot be read')

    for raw in inputs:
        path = Path(raw)
        if not path.is_dir():
            files.append(path)
            continue
        entries = []
        for root, folders, names in os.walk(path, onerror=unreadable):
            folders.sort()
            problems.extend(f'{Path(root) / d}: linked directory not followed'
                            for d in folders if (Path(root) / d).is_symlink())
            entries.extend(Path(root) / name for name in sorted(names))
        xml = [p for p in entries if p.suffix.lower() == '.xml']
        exported = {(p.parent, p.stem.lower()) for p in xml}
        # An FMB without its export is listed so that it fails visibly.
        orphans = [p for p in entries if p.suffix.lower() == '.fmb'
                   and (p.parent, f'{p.stem.lower()}_fmb') not in exported]
        if not xml and not orphans:
            problems.append(f'{path}: no XML or FMB file')
        files.extend(xml + orphans)
    # The same file reached through two paths is analysed once.
    return list({os.path.realpath(p): p for p in files}.values()), problems


def output_name(module):
    safe = re.sub(r'[^\w$#-]', '_', module)
    if safe != module or len(safe) > 60:
        safe = f'{safe[:60]}-{hashlib.sha256(module.encode()).hexdigest()[:8]}'
    return safe + '.json'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', nargs='+', help='Forms XML files or directories')
    parser.add_argument('--out-dir', required=True, type=Path)
    parser.add_argument('--force', action='store_true', help='overwrite existing reports')
    args = parser.parse_args(argv)

    files, problems = collect(args.inputs)
    for problem in problems:
        print(f'FAIL {printable(problem)}', file=sys.stderr)
    if not files:
        return 1
    try:
        args.out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        print(f'FAIL cannot create output directory: {printable(str(error))}', file=sys.stderr)
        return 1

    # Two files declaring one module are both refused: the script cannot tell which is current.
    sources = {os.path.realpath(path) for path in files}
    owners = Counter()
    for path in files:
        try:
            owners[output_name(analyse(path)['module'])] += 1
        except (Rejected, OSError, RecursionError, UnicodeError):
            pass

    failed = len(problems)
    for path in files:
        try:
            report = analyse(path)
            name = output_name(report['module'])
            target = args.out_dir / name
            if owners[name] > 1:
                raise Rejected(f'duplicate module name "{report["module"]}": '
                               'analyse the wanted file alone')
            # Serialise and encode first so that a failure leaves no truncated report.
            content = json.dumps(report, ensure_ascii=False, indent=2).encode('utf-8')
            if args.force:
                if (target.is_symlink() or os.path.realpath(target) in sources
                        or (target.exists() and (not target.is_file() or target.stat().st_nlink > 1))):
                    raise Rejected('refusing to replace a source, link or special file')
                # Replace the directory entry without opening the previous file for writing.
                with tempfile.TemporaryDirectory(dir=args.out_dir) as staging:
                    pending = Path(staging) / 'report.json'
                    pending.write_bytes(content)
                    pending.replace(target)
            else:
                with target.open('xb') as stream:
                    stream.write(content)
        except FileExistsError:
            print(f'FAIL {printable(str(path))}: report already exists, use --force',
                  file=sys.stderr)
            failed += 1
        except (Rejected, OSError, RecursionError, UnicodeError) as error:
            print(f'FAIL {printable(str(path))}: {printable(str(error))}', file=sys.stderr)
            failed += 1
        else:
            counts = report['counts']
            print(f'OK {printable(report["module"])}: {counts.get("Block", 0)} blocks, '
                  f'{counts.get("Item", 0)} items, {counts.get("Trigger", 0)} triggers, '
                  f'{counts.get("ProgramUnit", 0)} program units, '
                  f'{len(report["warnings"])} warnings -> {printable(str(target))}')
            for warning in report['warnings']:
                print(f'  WARN {warning["code"]} ({len(warning["objects"])})')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
