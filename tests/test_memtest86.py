"""Tests for official PassMark MemTest86 ISO support (#524)."""
import fnmatch
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import MagicMock as MM, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import distro
from scripts import grub

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENUS_DIR = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus')
MENUS_ZIP = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus.zip')
MEMTEST86_MENU = 'memtest86.d/iso-generic.cfg'
MEMTEST86PLUS_MENU = 'memtest86+.d/iso-generic.cfg'

# File list reported by 7-Zip for the official memtest86-iso.iso.
OFFICIAL_ISO_FILES = [
    'BOOT.CAT',
    'MEMTEST.IMG',
    '[BOOT]\\Boot-HardDisk.img',
]


def read_menu(relpath):
    with open(os.path.join(MENUS_DIR, *relpath.split('/')), encoding='utf-8') as f:
        return f.read().replace('\r\n', '\n')


def read_zip_menu(relpath):
    with zipfile.ZipFile(MENUS_ZIP) as z:
        return z.read(relpath).decode('utf-8').replace('\r\n', '\n')


def iso_globs(relpath):
    text = read_menu(relpath)
    m = re.search(r'for isofile in (.+); do', text)
    if not m:
        return []
    return [g[len('$isopath/'):] if g.startswith('$isopath/') else g
            for g in m.group(1).split()]


class MemTest86DetectionTests(unittest.TestCase):

    def test_official_iso_is_detected_as_memtest86(self):
        with patch('scripts.iso.isolinux_bin_exist', MM(return_value=False)), \
             patch('scripts._7zip.list_iso', MM(return_value=OFFICIAL_ISO_FILES)), \
             patch('os.walk', MM(return_value=[])):
            self.assertEqual(
                distro.distro('{iso-cfg-dir}', 'memtest86-iso.iso'),
                'memtest86')

    def test_file_list_detection_is_case_insensitive(self):
        self.assertEqual(
            distro.detect_iso_from_file_list(
                ['boot.cat', 'memtest.img', '[boot]\\boot-harddisk.img']),
            'memtest86')
        # A bare MEMTEST.IMG keeps the legacy memtest classification.
        self.assertEqual(distro.detect_iso_from_file_list(['MEMTEST.IMG']),
                         'memtest')
        self.assertEqual(
            distro.detect_iso_from_file_list(['mt86.png', 'isolinux']),
            'raw_iso')


class MemTest86GrubEntryTests(unittest.TestCase):

    def setUp(self):
        self._old_usb_mount = config.usb_mount
        self._old_image_path = config.image_path
        self._old_distro = config.distro
        self.tmpdir = tempfile.mkdtemp(prefix='mbusb-524-')
        config.usb_mount = self.tmpdir
        config.distro = 'memtest86'
        self.grub_cfg = os.path.join(self.tmpdir, 'multibootusb', 'grub',
                                     'grub.cfg')
        os.makedirs(os.path.dirname(self.grub_cfg), exist_ok=True)
        with open(self.grub_cfg, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# multibootusb grub.cfg\n')

    def tearDown(self):
        config.usb_mount = self._old_usb_mount
        config.image_path = self._old_image_path
        config.distro = self._old_distro
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _generate(self, iso_name='memtest86-iso.iso'):
        config.image_path = os.path.join(self.tmpdir, iso_name)
        with patch('scripts.iso.isolinux_bin_dir', return_value=False), \
             patch('scripts.iso.get_file_list', return_value=[]), \
             patch('scripts.iso.iso_size', return_value=1024):
            grub.mbusb_update_grub_cfg()
        with open(self.grub_cfg, 'r', encoding='utf-8') as f:
            return f.read()

    def test_memtest86_entry_chainloads_memtest_img_on_uefi(self):
        content = self._generate()
        self.assertIn(
            "     menuentry memtest86-iso {\n"
            "    search --set -f /multibootusb/memtest86-iso/MEMTEST.IMG\n"
            '    if [ "x${grub_platform}" == "xefi" ]; then\n'
            "      insmod part_gpt\n"
            "      loopback mbu_mt86 /multibootusb/memtest86-iso/MEMTEST.IMG\n"
            "      chainloader (mbu_mt86,gpt1)/EFI/BOOT/BOOTX64.EFI\n"
            "    else\n"
            '      echo "MemTest86 requires UEFI boot"\n'
            "    fi\n"
            "}\n",
            content)
        self.assertIn('#start memtest86-iso\n', content)
        self.assertIn('#end memtest86-iso\n', content)
        self.assertNotIn('BISOLINUX/MEMTEST', content)
        self.assertNotIn('linux16', content)

    def test_memtest86_entry_quotes_iso_name_with_spaces(self):
        content = self._generate('Memtest86 11.2 iso.iso')
        path = "'/multibootusb/Memtest86 11.2 iso/MEMTEST.IMG'"
        self.assertIn('search --set -f ' + path + '\n', content)
        self.assertIn('loopback mbu_mt86 ' + path + '\n', content)


class MemTest86MenuTests(unittest.TestCase):

    def test_menu_matches_memtest86_iso_names_case_insensitively(self):
        text = read_menu(MEMTEST86_MENU)
        m = re.search(r"if regexp '([^']+)' \"\$isofile\"; then", text)
        self.assertIsNotNone(m)
        pattern = m.group(1)
        for name in ('memtest86-iso.iso', 'Memtest86-iso.iso',
                     'Memtest86-4.3.7.iso', 'MEMTEST86-11.2.ISO'):
            self.assertTrue(
                re.search(pattern, '/multibootusb/iso/' + name), name)
        # Memtest86+ images are still handled by the memtest86+ menu.
        self.assertIsNone(
            re.search(pattern, '/multibootusb/iso/memtest86+-5.31b.iso'))

    def test_menu_boots_official_layout_from_memtest_img(self):
        text = read_menu(MEMTEST86_MENU)
        for token in (
                'if [ -e (loop)/MEMTEST.IMG ]; then',
                'insmod part_gpt',
                'loopback mbu_mt86 (loop)/MEMTEST.IMG',
                'chainloader (mbu_mt86,gpt1)/EFI/BOOT/BOOTX64.EFI',
                'menuentry "MemTest86 requires UEFI boot"'):
            self.assertIn(token, text)

    def test_menu_keeps_legacy_isolinux_and_efi_entries(self):
        text = read_menu(MEMTEST86_MENU)
        self.assertIn(
            'elif [ "x${grub_platform}" == "xpc" ]; then', text)
        self.assertEqual(text.count('linux16 (loop)/isolinux/memtest'), 5)
        self.assertIn('chainloader (loop)/efi/boot/bootx64.efi', text)
        self.assertIn('chainloader (loop)/efi/boot/bootia32.efi', text)

    def test_memtest86_plus_menu_no_longer_claims_official_iso(self):
        globs = iso_globs(MEMTEST86PLUS_MENU)
        self.assertTrue(globs)
        self.assertFalse(
            any(fnmatch.fnmatchcase('memtest86-iso.iso', g) for g in globs),
            globs)
        self.assertTrue(
            any(fnmatch.fnmatchcase('memtest86+-5.31b.iso', g) for g in globs),
            globs)

    def test_menus_zip_entries_match_disk_and_include_fix(self):
        with zipfile.ZipFile(MENUS_ZIP) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), 243)
            in_zip = z.read(MEMTEST86_MENU).decode('utf-8')
        self.assertIn('chainloader (mbu_mt86,gpt1)/EFI/BOOT/BOOTX64.EFI',
                      in_zip)
        self.assertEqual(read_menu(MEMTEST86_MENU), read_zip_menu(MEMTEST86_MENU))
        self.assertEqual(read_menu(MEMTEST86PLUS_MENU),
                         read_zip_menu(MEMTEST86PLUS_MENU))


if __name__ == '__main__':
    unittest.main()