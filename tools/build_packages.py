#!/usr/bin/env python3
"""Deterministically build NEMESIS packages, USB installers and source snapshots.

No external Python dependencies. To add a new package, create a subdirectory
under packages/ containing NEMESIS.data and build.json. The package archive
includes its manifest, README, svc/, scripts/, bin/ etc.; excludes tests and
build.json. The source archive includes both, excluding caches/hidden files.
"""
from __future__ import annotations

import argparse
import configparser
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
DATE = (2026, 10, 15, 0, 0, 0)
SKIP_DIRS = {'__pycache__', '.pytest_cache', '.mypy_cache'}


def add_zip(z: ZipFile, path: str, contents: bytes, *, executable: bool = False) -> None:
    info = ZipInfo(path, DATE)
    info.create_system = 3
    info.external_attr = ((0o100755 if executable else 0o100644) << 16)
    info.compress_type = ZIP_DEFLATED
    z.writestr(info, contents)


def build(pkg_dir: Path, out_dir: Path) -> list[Path]:
    cfg = configparser.ConfigParser(interpolation=None)
    with (pkg_dir / 'NEMESIS.data').open(encoding='utf-8') as file:
        cfg.read_file(file)
    manifest = cfg['nemesis']
    pkg_id = manifest.get('id', '').strip()
    descriptor_version = manifest.get('version', '').strip()
    version = manifest.get('package-version', '').strip()
    if not pkg_id or descriptor_version != '1.1' or not version:
        raise ValueError(f'{pkg_dir}: requires id, version=1.1 and package-version')
    if not all(p.isdigit() for p in version.split('.')):
        raise ValueError(f'{pkg_dir}: invalid package-version {version!r}')
    setting = json.loads((pkg_dir / 'build.json').read_text())
    stem = setting['artifact_stem']
    if not stem or any(ch in stem for ch in '/\\ '):
        raise ValueError(f'{pkg_dir}: invalid artifact stem')
    artifact = f'{stem}-v{version}'
    members = sorted(
        (path for path in pkg_dir.rglob('*') if path.is_file()
         and not any(part.startswith('.') or part in SKIP_DIRS
                     for part in path.relative_to(pkg_dir).parts)),
        key=lambda path: (path.name != 'NEMESIS.data', path.as_posix())
    )
    runtime = [path for path in members
               if path.name != 'build.json' and 'tests' not in path.relative_to(pkg_dir).parts]
    output_pkg = out_dir / f'{artifact}.nemesis.zip'
    with ZipFile(output_pkg, 'w') as z:
        for path in runtime:
            relative = path.relative_to(pkg_dir).as_posix()
            add_zip(z, relative, path.read_bytes(), executable=path.suffix == '.sh')

    output_usb = out_dir / f'{artifact}.USB.zip'
    usb_descriptor = ('[nemesis]\nversion=1.1\ntype=install\n'
                      'path=packages/' + output_pkg.name + '\n').encode('utf-8')
    with ZipFile(output_usb, 'w') as z:
        add_zip(z, 'NEMESIS.data', usb_descriptor)
        add_zip(z, 'packages/' + output_pkg.name, output_pkg.read_bytes())

    output_source = out_dir / f'{artifact}.source.zip'
    with ZipFile(output_source, 'w') as z:
        for path in members:
            relative = path.relative_to(pkg_dir).as_posix()
            add_zip(z, relative, path.read_bytes(), executable=path.suffix in ('.sh', '.py'))

    print(f'{pkg_id}: {len(runtime)} runtime files, {len(members)} source files')
    return [output_pkg, output_usb, output_source]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'dist')
    args = parser.parse_args()
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=True)

    package_dirs = sorted(p for p in (ROOT / 'packages').iterdir()
                          if p.is_dir() and (p / 'NEMESIS.data').is_file())
    if not package_dirs:
        raise SystemExit('No package directories with NEMESIS.data were found')

    built = []
    for folder in package_dirs:
        built.extend(build(folder, output))
    digest_file = output / 'SHA256SUMS'
    digest_file.write_text(''.join(
        f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n'
        for p in sorted(built, key=lambda p: p.name)), encoding='utf-8')
    for path in built + [digest_file]:
        print(f'  {path.name} ({path.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
