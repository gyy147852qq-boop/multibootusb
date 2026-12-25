"""Tests for architecture preference in generated loopback.cfg (#329)."""
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import grub


ISO_BASE = 'manjaro-kde-17.0-stable-x86_64'
SYSLINUX_DIR = 'manjaro/boot/syslinux'


def _manjaro_block(arch):
    return (
        'LABEL start\n'
        'MENU LABEL start\n'
        'KERNEL /manjaro/boot/%s/vmlinuz\n'
        'INITRD /manjaro/boot/intel_ucode.img,/manjaro/boot/%s/initramfs.img\n'
        'APPEND misobasedir=manjaro misolabel=MANJARO_KDE_1700\n' % (arch, arch)
    )


class ArchSelectionBase(unittest.TestCase):
    def setUp(self):
        self._old_usb_mount = config.usb_mount
        self._old_image_path = config.image_path
        self.tmpdir = tempfile.mkdtemp(prefix='mbusb-329-')
        config.usb_mount = self.tmpdir

    def tearDown(self):
        config.usb_mount = self._old_usb_mount
        config.image_path = self._old_image_path
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _setup_iso(self, iso_name=ISO_BASE + '.iso'):
        config.image_path = os.path.join(self.tmpdir, iso_name)
        iso_base = os.path.splitext(iso_name)[0]
        install_dir = os.path.join(self.tmpdir, 'multibootusb', iso_base)
        for arch in ('x86_64', 'i686'):
            base = os.path.join(install_dir, 'manjaro', 'boot', arch)
            os.makedirs(base, exist_ok=True)
            for name in ('vmlinuz', 'initramfs.img'):
                with open(os.path.join(base, name), 'wb') as f:
                    f.write(b'\0')
        with open(os.path.join(install_dir, 'manjaro', 'boot',
                               'intel_ucode.img'), 'wb') as f:
            f.write(b'\0')
        syslinux_dir = os.path.join(install_dir, *SYSLINUX_DIR.split('/'))
        os.makedirs(syslinux_dir, exist_ok=True)
        return install_dir, syslinux_dir

    def _write(self, syslinux_dir, name, text):
        with open(os.path.join(syslinux_dir, name), 'w',
                  encoding='utf-8', newline='\n') as f:
            f.write(text)

    def _convert(self, install_dir, walk=None):
        patcher = patch('scripts.grub.os.walk', return_value=walk) \
            if walk else None
        if patcher:
            patcher.start()
        try:
            with patch('scripts.iso.isolinux_bin_dir',
                       return_value='isolinux'):
                out_path = grub.iso2grub2(install_dir, 'loopback.cfg')
        finally:
            if patcher:
                patcher.stop()
        with open(out_path, 'r', encoding='utf-8') as f:
            return f.read()


class TestArchSelection(ArchSelectionBase):
    def test_separate_arch_cfg_files_prefer_x86_64(self):
        install_dir, syslinux_dir = self._setup_iso()
        self._write(syslinux_dir, 'i686.cfg', _manjaro_block('i686'))
        self._write(syslinux_dir, 'x86_64.cfg', _manjaro_block('x86_64'))
        # Simulate the old first-come-first-served walk order.
        walk = [(syslinux_dir, [], ['i686.cfg', 'x86_64.cfg'])]
        output = self._convert(install_dir, walk=walk)

        x64 = output.index('menuentry "start (x86_64)"')
        x86 = output.index('menuentry "start (i686)"')
        self.assertLess(x64, x86)
        self.assertIn('linux /multibootusb/' + ISO_BASE +
                      '/manjaro/boot/x86_64/vmlinuz', output)
        self.assertIn('initrd /multibootusb/' + ISO_BASE +
                      '/manjaro/boot/intel_ucode.img'
                      ' /multibootusb/' + ISO_BASE +
                      '/manjaro/boot/x86_64/initramfs.img', output)

    def test_same_file_arch_blocks_prefer_x86_64(self):
        install_dir, syslinux_dir = self._setup_iso()
        self._write(syslinux_dir, 'miso.cfg',
                    _manjaro_block('i686') + _manjaro_block('x86_64'))
        output = self._convert(install_dir)

        x64 = output.index('menuentry "start (x86_64)"')
        x86 = output.index('menuentry "start (i686)"')
        self.assertLess(x64, x86)

    def test_i686_iso_prefers_i686_config(self):
        install_dir, syslinux_dir = self._setup_iso(
            iso_name='manjaro-kde-17.0-stable-i686.iso')
        self._write(syslinux_dir, 'x86_64.cfg', _manjaro_block('x86_64'))
        self._write(syslinux_dir, 'i686.cfg', _manjaro_block('i686'))
        walk = [(syslinux_dir, [], ['x86_64.cfg', 'i686.cfg'])]
        output = self._convert(install_dir, walk=walk)

        x86 = output.index('menuentry "start (i686)"')
        x64 = output.index('menuentry "start (x86_64)"')
        self.assertLess(x86, x64)

    def test_duplicate_neutral_entries_use_sorted_file_order(self):
        install_dir, syslinux_dir = self._setup_iso()
        cfg = ('LABEL live\n'
               'MENU LABEL Boot Live\n'
               'KERNEL /manjaro/boot/vmlinuz\n')
        self._write(syslinux_dir, 'b.cfg', cfg)
        self._write(syslinux_dir, 'a.cfg', cfg)
        walk = [(syslinux_dir, [], ['b.cfg', 'a.cfg'])]
        output = self._convert(install_dir, walk=walk)

        self.assertIn('Extracted from', output)
        self.assertLess(output.index('a.cfg'),
                        output.index("'Boot Live' is superceded"))
        self.assertEqual(output.count('menuentry "Boot Live"'), 1)


if __name__ == '__main__':
    unittest.main()