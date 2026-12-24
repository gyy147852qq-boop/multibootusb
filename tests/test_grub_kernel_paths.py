"""Tests for kernel/initrd path resolution in generated loopback.cfg (#467)."""
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import grub


ISO_NAME = 'blackarch-linux-live-2019.06.01-x86_64.iso'
ISO_BASE = 'blackarch-linux-live-2019.06.01-x86_64'
ISOLINUX_DIR = 'blackarch/boot/syslinux'
DISTRO_ROOT = 'multibootusb/' + ISO_BASE + '/blackarch'


class KernelPathResolveBase(unittest.TestCase):
    def setUp(self):
        self._old_usb_mount = config.usb_mount
        self._old_image_path = config.image_path
        self.tmpdir = tempfile.mkdtemp(prefix='mbusb-467-')
        config.usb_mount = self.tmpdir
        config.image_path = os.path.join(self.tmpdir, ISO_NAME)
        self.install_dir = os.path.join(self.tmpdir, 'multibootusb', ISO_BASE)
        self.syslinux_dir = os.path.join(
            self.install_dir, 'blackarch', 'boot', 'syslinux')

    def tearDown(self):
        config.usb_mount = self._old_usb_mount
        config.image_path = self._old_image_path
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _touch(self, *parts):
        path = os.path.join(*parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(b'\0')
        return path

    def _make_archiso_tree(self):
        self._touch(self.install_dir, 'blackarch', 'boot', 'x86_64', 'vmlinuz')
        self._touch(self.install_dir, 'blackarch', 'boot', 'intel_ucode.img')
        self._touch(self.install_dir, 'blackarch', 'boot', 'amd_ucode.img')
        self._touch(self.install_dir, 'blackarch', 'boot', 'x86_64',
                    'archiso.img')


class TestLocateKernelFile(KernelPathResolveBase):
    def test_blackarch_kernel_resolved_through_distro_ancestors(self):
        self._make_archiso_tree()
        self.assertEqual(
            grub.locate_kernel_file('boot/x86_64/vmlinuz', ISOLINUX_DIR),
            '/' + DISTRO_ROOT + '/boot/x86_64/vmlinuz')

    def test_blackarch_kernel_with_leading_slash(self):
        self._make_archiso_tree()
        self.assertEqual(
            grub.locate_kernel_file('/boot/x86_64/vmlinuz', ISOLINUX_DIR),
            '/' + DISTRO_ROOT + '/boot/x86_64/vmlinuz')

    def test_blackarch_kernel_with_windows_separators(self):
        self._make_archiso_tree()
        self.assertEqual(
            grub.locate_kernel_file(r'boot\x86_64\vmlinuz',
                                    r'blackarch\boot\syslinux'),
            '/' + DISTRO_ROOT + '/boot/x86_64/vmlinuz')

    def test_blackarch_initrd_referenced_with_distro_root_prefix(self):
        self._make_archiso_tree()
        prefixed = '/multibootusb/' + ISO_BASE + '/blackarch/boot/x86_64/archiso.img'
        # File lives under the drive-relative path, so it is accepted as is.
        self.assertEqual(
            grub.locate_kernel_file(prefixed, ISOLINUX_DIR), prefixed)

    def test_file_already_at_usb_root_is_accepted_as_is(self):
        self._touch(self.tmpdir, 'custom', 'bzImage')
        self.assertEqual(
            grub.locate_kernel_file('custom/bzImage', ISOLINUX_DIR),
            '/custom/bzImage')

    def test_missing_file_returns_original_spec_untouched(self):
        self._make_archiso_tree()
        self.assertEqual(
            grub.locate_kernel_file('boot/missing.img', ISOLINUX_DIR),
            'boot/missing.img')
        self.assertEqual(
            grub.locate_kernel_file('/boot/missing.img', ISOLINUX_DIR),
            '/boot/missing.img')

    def test_classic_isolinux_dir_still_resolves(self):
        self._touch(self.install_dir, 'isolinux', 'boot', 'vmlinuz')
        self.assertEqual(
            grub.locate_kernel_file('boot/vmlinuz', 'isolinux'),
            '/multibootusb/' + ISO_BASE + '/isolinux/boot/vmlinuz')

    def test_legacy_arch_fallback_still_resolves(self):
        self._touch(self.install_dir, 'arch', 'boot', 'bzImage')
        self.assertEqual(
            grub.locate_kernel_file('boot/bzImage', 'isolinux'),
            '/multibootusb/' + ISO_BASE + '/arch/boot/bzImage')

    def test_search_dirs_prefer_isolinux_dir_then_ancestors(self):
        dirs = grub._kernel_search_dirs(ISO_BASE, ISOLINUX_DIR)
        base = 'multibootusb/' + ISO_BASE
        expected = [
            base.replace('/', os.sep) + os.sep + 'blackarch' + os.sep + 'boot' + os.sep + 'syslinux',
            base.replace('/', os.sep) + os.sep + 'blackarch' + os.sep + 'boot',
            base.replace('/', os.sep) + os.sep + 'blackarch',
            base.replace('/', os.sep),
            base.replace('/', os.sep) + os.sep + 'arch',
        ]
        self.assertEqual(dirs, expected)
        # No duplicates when the isolinux dir is already the 'arch' dir.
        dirs = grub._kernel_search_dirs(ISO_BASE, 'arch')
        self.assertEqual(dirs, [os.path.join('multibootusb', ISO_BASE, 'arch'),
                                os.path.join('multibootusb', ISO_BASE)])


class TestTweakBootfilePath(KernelPathResolveBase):
    def test_multiple_initrd_paths_resolved_individually(self):
        self._make_archiso_tree()
        spec = 'boot/intel_ucode.img,boot/amd_ucode.img,boot/x86_64/archiso.img'
        expected = ' '.join('/' + DISTRO_ROOT + '/' + p for p in [
            'boot/intel_ucode.img',
            'boot/amd_ucode.img',
            'boot/x86_64/archiso.img',
        ])
        self.assertEqual(
            grub.tweak_bootfile_path(spec, ISOLINUX_DIR), expected)

    def test_extract_initrd_params_uses_ancestor_dirs(self):
        self._make_archiso_tree()
        initrd_line, others = grub.extract_initrd_params_and_fix_kernel(
            'linux boot/x86_64/vmlinuz initrd=boot/intel_ucode.img,'
            'boot/x86_64/archiso.img archisobasedir=blackarch',
            ISOLINUX_DIR)
        self.assertEqual(
            initrd_line,
            'initrd /' + DISTRO_ROOT + '/boot/intel_ucode.img'
            ' /' + DISTRO_ROOT + '/boot/x86_64/archiso.img')
        self.assertEqual(
            others,
            'linux /' + DISTRO_ROOT + '/boot/x86_64/vmlinuz'
            ' archisobasedir=blackarch')


class TestIso2Grub2EndToEnd(KernelPathResolveBase):
    def test_generated_loopback_cfg_has_resolved_paths(self):
        self._make_archiso_tree()
        os.makedirs(self.syslinux_dir, exist_ok=True)
        cfg = (
            'LABEL blackarch\n'
            'TEXT HELP\n'
            'Boot BlackArch Linux (x86_64)\n'
            'ENDTEXT\n'
            'MENU LABEL Boot BlackArch Linux\n'
            'LINUX boot/x86_64/vmlinuz\n'
            'INITRD boot/intel_ucode.img,boot/amd_ucode.img,'
            'boot/x86_64/archiso.img\n'
            'APPEND archisobasedir=blackarch archisolabel=BLACKARCH_201905\n'
        )
        with open(os.path.join(self.syslinux_dir, 'archiso_sys.cfg'), 'w',
                  encoding='utf-8', newline='\n') as f:
            f.write(cfg)

        with patch('scripts.iso.isolinux_bin_dir', return_value=ISOLINUX_DIR):
            out_path = grub.iso2grub2(self.install_dir, 'loopback.cfg')

        self.assertEqual(
            out_path.replace('\\', '/'),
            os.path.join(self.install_dir, 'loopback.cfg').replace('\\', '/'))
        with open(out_path, 'r', encoding='utf-8') as f:
            output = f.read()

        self.assertIn(
            '    linux /' + DISTRO_ROOT + '/boot/x86_64/vmlinuz'
            ' archisobasedir=blackarch archisolabel=BLACKARCH_201905\n',
            output)
        self.assertIn(
            '    initrd /' + DISTRO_ROOT + '/boot/intel_ucode.img'
            ' /' + DISTRO_ROOT + '/boot/amd_ucode.img'
            ' /' + DISTRO_ROOT + '/boot/x86_64/archiso.img\n',
            output)
        self.assertNotIn('linux boot/x86_64/vmlinuz', output)


if __name__ == '__main__':
    unittest.main()