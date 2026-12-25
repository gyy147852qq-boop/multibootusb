import contextlib
import os
import runpy
import sys
import types
import unittest
from unittest import mock

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_MBUSBDIR = os.path.join(REPO_ROOT, 'data', 'multibootusb')
MBUSB_DEST = '/usr/share/multibootusb/data/multibootusb'
GRUB_PREFIX = MBUSB_DEST + '/grub'


def normalize(path):
    return path.replace('\\', '/')


@contextlib.contextmanager
def patched_setup(fake_setup):
    """Replace setuptools.setup, stubbing setuptools when it is not installed."""
    try:
        import setuptools
    except ImportError:
        stub = types.ModuleType('setuptools')
        stub.setup = fake_setup
        with mock.patch.dict(sys.modules, {'setuptools': stub}):
            yield
    else:
        with mock.patch.object(setuptools, 'setup', fake_setup):
            yield


def capture_setup_kwargs():
    """Execute setup.py with setuptools.setup replaced and return its kwargs."""
    captured = {}

    def fake_setup(**kwargs):
        captured.update(kwargs)

    old_cwd = os.getcwd()
    try:
        os.chdir(REPO_ROOT)
        with patched_setup(fake_setup):
            runpy.run_path(os.path.join(REPO_ROOT, 'setup.py'))
    finally:
        os.chdir(old_cwd)
    return captured


def iter_data_files(data_files):
    """Yield (destination, source) pairs from setuptools data_files."""
    if isinstance(data_files, dict):
        items = data_files.items()
    else:
        items = data_files
    for dest, sources in items:
        if isinstance(sources, str):
            sources = [sources]
        for source in sources:
            yield normalize(dest), normalize(source)


class SetupDataFilesTests(unittest.TestCase):
    """#413: every resource referenced from the USB root must be installed."""

    @classmethod
    def setUpClass(cls):
        cls.setup_kwargs = capture_setup_kwargs()
        raw = cls.setup_kwargs.get('data_files', [])
        if isinstance(raw, dict):
            cls.data_file_entries = [(normalize(dest), sources)
                                     for dest, sources in raw.items()]
        else:
            cls.data_file_entries = [(normalize(dest), sources)
                                     for dest, sources in raw]
        cls.data_files = list(iter_data_files(raw))
        cls.by_dest = {}
        for dest, source in cls.data_files:
            cls.by_dest.setdefault(dest, []).append(source)

    def test_setup_ran(self):
        self.assertEqual(self.setup_kwargs.get('name'), 'multibootusb')

    def test_reactos_mboot_and_plop_helpers_installed(self):
        # syslinux.cfg generated for ReactOS uses "COM32 mboot.c32" and the
        # Plop menu entries use /multibootusb/plpbt, both relative to the USB
        # root, so both files must land in data/multibootusb on install.
        installed = self.by_dest.get(MBUSB_DEST, [])
        for name in ('mboot.c32', 'plpbt'):
            with self.subTest(name=name):
                self.assertIn('data/multibootusb/' + name, installed)
                self.assertTrue(os.path.isfile(os.path.join(DATA_MBUSBDIR, name)))

    def test_every_top_level_file_is_installed(self):
        on_disk = [f for f in os.listdir(DATA_MBUSBDIR)
                   if os.path.isfile(os.path.join(DATA_MBUSBDIR, f))]
        self.assertTrue(on_disk)
        installed = set(self.by_dest.get(MBUSB_DEST, []))
        missing = sorted(f for f in on_disk
                         if 'data/multibootusb/' + f not in installed)
        self.assertEqual(missing, [])

    def test_grub_subdirectory_still_installed(self):
        grub_root = self.by_dest.get(GRUB_PREFIX, [])
        for name in ('menus.zip', 'grub.cfg', 'core.img', 'unicode.pf2'):
            with self.subTest(name=name):
                self.assertIn('data/multibootusb/grub/' + name, grub_root)
        for subdir in ('i386-pc', 'x86_64-efi'):
            with self.subTest(subdir=subdir):
                sources = self.by_dest.get(GRUB_PREFIX + '/' + subdir, [])
                self.assertTrue(sources)
                self.assertTrue(all(s.startswith('data/multibootusb/grub/' + subdir + '/')
                                    for s in sources))
        # Subdirectory entries must not leak into the top-level directory.
        top_level = self.by_dest.get(MBUSB_DEST, [])
        self.assertFalse(any(s.startswith('data/multibootusb/grub/') for s in top_level))

    def test_mbusb_resources_installed_once(self):
        sources = [source for _, source in self.data_files
                   if source.startswith('data/multibootusb/')]
        duplicates = sorted({s for s in sources if sources.count(s) > 1})
        self.assertEqual(duplicates, [])

    def test_each_destination_listed_once(self):
        # deb packaging collapses data_files into a destination -> files map,
        # so entries sharing a destination overwrite each other and only the
        # last file list ends up installed (#525).
        dests = [dest for dest, _ in self.data_file_entries]
        duplicates = sorted({d for d in dests if dests.count(d) > 1})
        self.assertEqual(duplicates, [])

    def test_mbr_resources_installed_with_tools_png(self):
        # mbr.bin and gptmbr.bin are needed by syslinux_default() to flash the
        # boot sector. Collapse data_files the way deb packaging does (one
        # files list per destination, the last entry wins): separate entries
        # sharing data/tools used to leave only multibootusb.png installed (#525).
        collapsed = {}
        for dest, sources in self.data_file_entries:
            if isinstance(sources, str):
                sources = [sources]
            collapsed[dest] = [normalize(s) for s in sources]
        installed = collapsed.get('/usr/share/multibootusb/data/tools', [])
        for name in ('mbr.bin', 'gptmbr.bin', 'multibootusb.png'):
            with self.subTest(name=name):
                self.assertIn('data/tools/' + name, installed)
                self.assertTrue(os.path.isfile(
                    os.path.join(REPO_ROOT, 'data', 'tools', name)))


if __name__ == '__main__':
    unittest.main()