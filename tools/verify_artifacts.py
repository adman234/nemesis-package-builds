#!/usr/bin/env python3
"""Verify NEMESIS build outputs and expected USB install layout."""
import argparse
import configparser
import hashlib
import re
from io import StringIO
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def safe_members(z):
    names = z.namelist()
    if len(names) != len(set(names)):
        raise AssertionError('Duplicate zip members')
    for n in names:
        p = PurePosixPath(n)
        assert not p.is_absolute() and '..' not in p.parts and '\\' not in n, f'Unsafe path: {n}'
    assert z.testzip() is None, 'Corrupt ZIP'
    return names


def parse_ini(data: bytes):
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read_file(StringIO(data.decode('utf-8')))
    return cfg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=ROOT / 'dist')
    out = parser.parse_args().out.resolve()
    manifest = out / 'SHA256SUMS'
    assert manifest.is_file(), 'Missing SHA256SUMS'
    digests = {}
    for line in manifest.read_text().splitlines():
        checksum, filename = line.split('  ', 1)
        path = out / filename
        assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == checksum, f'Bad digest: {filename}'
        digests[filename] = checksum
    zips = list(out.glob('*.zip'))
    assert zips and len(digests) == len(zips), 'Missing or unlisted ZIP'

    for pkg_path in sorted(out.glob('*.nemesis.zip')):
        stem = pkg_path.name.removesuffix('.nemesis.zip')
        usb_path = out / f'{stem}.USB.zip'
        src_path = out / f'{stem}.source.zip'
        assert usb_path.is_file() and src_path.is_file()
        with ZipFile(pkg_path) as pkg, ZipFile(usb_path) as usb, ZipFile(src_path) as src:
            pkgfiles = safe_members(pkg)
            usbfiles = safe_members(usb)
            srcfiles = safe_members(src)
            assert 'NEMESIS.data' in pkgfiles
            assert all(f not in ('build.json',) and not f.startswith('tests/') for f in pkgfiles)
            assert 'build.json' in srcfiles, 'Source snapshot missing build configuration'
            cfg = parse_ini(pkg.read('NEMESIS.data'))
            assert cfg.has_section('nemesis')
            assert cfg['nemesis'].get('id', '').strip(), 'Missing package ID'
            meta = cfg['nemesis']
            assert meta.get('version') == '1.1', 'Package must use descriptor version 1.1'
            version = meta.get('package-version', '')
            assert re.fullmatch(r'[0-9]+(?:\.[0-9]+)*', version), 'Invalid package-version'
            assert stem.endswith('-v' + version), 'Artifact filename does not match package-version'
            assert meta.get('type', '').strip(), 'Missing 1.1 type field'
            assert not meta.get('types'), 'Legacy types key should not be used for 1.1'
            assert meta.get('short-desc', '').strip(), 'Missing short-desc'
            assert len(meta['short-desc']) <= 64, 'short-desc too long'
            assert len(meta.get('detailed-desc', '')) <= 256, 'detailed-desc too long'
            assert meta.get('os') and meta.get('models'), 'Missing compatibility metadata'
            assert 'depends' in meta, 'Missing depends field' 
            for hook in ('preinstall', 'postinstall', 'preuninstall', 'postuninstall'):
                if cfg['nemesis'].get(hook):
                    assert cfg['nemesis'][hook] in pkgfiles, f'Missing hook: {hook}'
            for section in cfg.sections():
                if section.startswith(('service.', 'app.')):
                    if cfg[section].get('kind', 'sh') == 'sh':
                        assert cfg[section].get('path', '') in pkgfiles, f'Missing script: {section}'
                    if section.startswith('service.'):
                        assert cfg[section].get('mode', 'restart') in ('restart', 'background', 'once')
            assert not (set(pkgfiles) - set(srcfiles)), 'Package runtime missing from source'
            for name in pkgfiles:
                assert pkg.read(name) == src.read(name), f'Packaged runtime differs from source: {name}'
            expected_zip_name = 'packages/' + pkg_path.name
            assert usbfiles == ['NEMESIS.data', expected_zip_name], f'USB layout changed: {usbfiles}'
            installer = parse_ini(usb.read('NEMESIS.data'))
            assert installer['nemesis']['type'] == 'install'
            assert installer['nemesis']['version'] == '1.1'
            assert installer['nemesis']['path'] == expected_zip_name
            assert usb.read(expected_zip_name) == pkg_path.read_bytes(), 'USB embedded ZIP does not match'
            print(f'PASS: {stem}: packaged members, source equality, USB descriptor, integrity')
    print('PASS: SHA256SUMS checksums and all archive members')


if __name__ == '__main__':
    main()
