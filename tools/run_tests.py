#!/usr/bin/env python3
"""Run mock service regression tests and validate Android shell scripts."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    packages = sorted(p for p in (ROOT/'packages').iterdir() if (p/'NEMESIS.data').is_file())
    if not packages:
        raise SystemExit('No NEMESIS package found')
    for pkg in packages:
        for script in sorted(pkg.rglob('*.sh')):
            print('Checking shell syntax:', script.relative_to(ROOT), flush=True)
            subprocess.run(['sh', '-n', str(script)], check=True, timeout=10)
            assert script.read_text().startswith('#!/system/bin/sh'), f'Missing Android shell shebang: {script}'
        tests = sorted((pkg/'tests').glob('test_*.py'))
        assert tests, f'Missing regression tests for {pkg.name}'
        for test in tests:
            print('Running:', test.relative_to(ROOT), flush=True)
            subprocess.run([sys.executable, str(test)], check=True, cwd=ROOT, timeout=70)
    print('PASS: all shell syntax and mock integration tests', flush=True)


if __name__ == '__main__':
    main()
