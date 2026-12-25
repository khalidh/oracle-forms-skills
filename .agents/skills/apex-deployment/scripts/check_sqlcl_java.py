#!/usr/bin/env python3
"""Report whether SQLcl and Java are available, without connecting to any database."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

VERSION = re.compile(r'SQLcl: Release (\S+)')
JAVA = re.compile(r'version "([^"]+)"')


def locate_sqlcl(explicit):
    candidates = [explicit, os.environ.get('SQLCL_PATH'), Path.cwd() / 'sqlcl/bin/sql']
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    return None


def run(command):
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=60,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as error:
        return None, str(error)
    return done.returncode, done.stdout + done.stderr


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sqlcl', help='path to the sql launcher (default: SQLCL_PATH, then ./sqlcl/bin/sql)')
    args = parser.parse_args(argv)

    failed = False
    sqlcl = locate_sqlcl(args.sqlcl)
    if sqlcl is None:
        print('sqlcl: NOT FOUND (set SQLCL_PATH or use --sqlcl)')
        failed = True
    else:
        code, output = run([str(sqlcl), '-v'])
        found = VERSION.search(output or '')
        if code == 0 and found:
            print(f'sqlcl: OK version={found[1]} path={sqlcl}')
        else:
            print(f'sqlcl: FAILED to report a version (exit {code}) path={sqlcl}')
            failed = True

    java = shutil.which('java')
    if java is None:
        print('java: NOT FOUND on PATH')
        failed = True
    else:
        code, output = run([java, '-version'])
        found = JAVA.search(output or '')
        if code == 0 and found:
            print(f'java: OK version={found[1]}')
        else:
            print(f'java: FAILED to report a version (exit {code})')
            failed = True

    print('minimum versions for SQLcl and APEX: non vérifié (aucune source locale)')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
