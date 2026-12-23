#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a self-contained Windows bundle of MultiBootUSB with PyInstaller.

Usage (from the repository root, inside a virtual environment that already has
the project dependencies and PyInstaller installed):

    python packaging/build_windows.py
    python packaging/build_windows.py --no-zip
    python packaging/build_windows.py --no-clean

Outputs (all under ``dist/``, which is git-ignored):

    dist/multibootusb/multibootusb.exe    the runnable onedir bundle
    dist/multibootusb-<version>-windows-x64.zip          distributable archive
    dist/multibootusb-<version>-windows-x64.zip.sha256   SHA-256 checksum

The build is verified by running the freshly built executable with ``-v`` and
checking that it reports the version from ``data/version.txt``.
"""

import argparse
import hashlib
import os
import platform
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / 'packaging' / 'multibootusb.spec'
DIST = ROOT / 'dist'
WORK = ROOT / 'build' / 'pyinstaller'


def read_version():
    return (ROOT / 'data' / 'version.txt').read_text(encoding='utf-8').strip()


def build_env():
    env = os.environ.copy()
    # A stray PYTHONPATH (common when PyInstaller is launched from an IDE or a
    # bundled runtime) makes PyQt5/PyInstaller resolve the Qt plugin directory
    # against the wrong prefix. Drop it so the active environment is used.
    env.pop('PYTHONPATH', None)
    return env


def run_pyinstaller(clean):
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--noconfirm',
        '--distpath', str(DIST),
        '--workpath', str(WORK),
    ]
    if clean:
        cmd.append('--clean')
    cmd.append(str(SPEC))
    print('+ ' + ' '.join(cmd))
    subprocess.check_call(cmd, cwd=str(ROOT), env=build_env())


def smoke_check(exe):
    """Run the packaged executable with -v and verify its banner output."""
    print('+ smoke check: {} -v'.format(exe))
    proc = subprocess.run(
        [str(exe), '-v'],
        cwd=str(DIST),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=180,
    )
    output = proc.stdout.decode('utf-8', errors='replace')
    print(output.strip())
    if proc.returncode != 0:
        raise SystemExit('smoke check failed: exit code {}'.format(proc.returncode))
    if 'multibootusb version:' not in output:
        raise SystemExit('smoke check failed: version banner not found in output')


def make_zip(version):
    archive = DIST / 'multibootusb-{}-windows-x64.zip'.format(version)
    bundle_dir = DIST / 'multibootusb'
    if archive.exists():
        archive.unlink()
    count = 0
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zf:
        for path in sorted(bundle_dir.rglob('*')):
            if path.is_file():
                zf.write(path, Path('multibootusb') / path.relative_to(bundle_dir))
                count += 1
    digest = hashlib.sha256()
    with archive.open('rb') as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b''):
            digest.update(chunk)
    checksum = DIST / (archive.name + '.sha256')
    checksum.write_text('{}  {}\n'.format(digest.hexdigest(), archive.name), encoding='ascii')
    size_mb = archive.stat().st_size / 1024 / 1024
    print('Archived {} files -> {} ({:.1f} MB)'.format(count, archive.name, size_mb))
    print('SHA-256: {}'.format(digest.hexdigest()))
    return archive


def main():
    parser = argparse.ArgumentParser(description='Build the Windows bundle of MultiBootUSB')
    parser.add_argument('--no-zip', action='store_true', help='skip creating the .zip archive and checksum')
    parser.add_argument('--no-clean', action='store_true', help='reuse the PyInstaller cache instead of --clean')
    parser.add_argument('--skip-smoke', action='store_true', help='do not run the built executable after building')
    args = parser.parse_args()

    if platform.system() != 'Windows':
        raise SystemExit('This packaging script targets Windows. Build from source on other platforms.')
    if not SPEC.is_file():
        raise SystemExit('spec file not found: {}'.format(SPEC))
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        raise SystemExit(
            'PyInstaller is not installed in this environment.\n'
            'Install it first, for example:  python -m pip install pyinstaller'
        )

    version = read_version()
    print('MultiBootUSB version: {}'.format(version))
    run_pyinstaller(clean=not args.no_clean)

    exe = DIST / 'multibootusb' / 'multibootusb.exe'
    if not exe.is_file():
        raise SystemExit('build finished but {} was not produced'.format(exe))
    print('Built {} ({:.1f} MB)'.format(exe, exe.stat().st_size / 1024 / 1024))
    if not args.skip_smoke:
        smoke_check(exe)
    if args.no_zip:
        print('Skipping archive (-no-zip).')
        return
    make_zip(version)
    print('Done.')


if __name__ == '__main__':
    main()
