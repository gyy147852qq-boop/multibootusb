"""Tests for refusing a second Windows ISO that would overwrite root files (#476)."""
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import install


class WindowsRootDetectionTests(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory(prefix='mbusb-476-')
        self.usb_mount = self.tmpdir.name

    def tearDown(self):
        self.tmpdir.cleanup()

    def touch(self, *parts):
        path = os.path.join(self.usb_mount, *parts)
        os.makedirs(os.path.dirname(path) or self.usb_mount, exist_ok=True)
        open(path, 'w').close()
        return path

    def test_empty_usb_has_no_windows_conflict(self):
        self.assertEqual(install.windows_root_install_files(self.usb_mount), [])
        self.assertIsNone(install.windows_install_conflict(self.usb_mount))

    def test_bootmgr_detected_case_insensitively(self):
        self.touch('BOOTMGR')
        self.assertEqual(install.windows_root_install_files(self.usb_mount),
                         ['bootmgr'])

    def test_bootmgr_efi_detected_case_insensitively(self):
        self.touch('BootMgr.EFI')
        self.assertEqual(install.windows_root_install_files(self.usb_mount),
                         ['bootmgr.efi'])

    def test_sources_boot_wim_detected_case_insensitively(self):
        self.touch('Sources', 'Boot.WIM')
        self.assertEqual(install.windows_root_install_files(self.usb_mount),
                         ['sources/boot.wim'])

    def test_unrelated_sources_directory_is_not_a_conflict(self):
        self.touch('sources', 'install.wim')
        self.touch('sources', 'readme.txt')
        self.assertEqual(install.windows_root_install_files(self.usb_mount), [])

    def test_nested_bootmgr_is_ignored(self):
        self.touch('multibootusb', 'win10', 'bootmgr')
        self.assertEqual(install.windows_root_install_files(self.usb_mount), [])

    def test_conflict_message_explains_overwrite_and_resolution(self):
        self.touch('bootmgr')
        self.touch('sources', 'boot.wim')
        message = install.windows_install_conflict(self.usb_mount)
        self.assertIsNotNone(message)
        self.assertIn('bootmgr', message)
        self.assertIn('sources/boot.wim', message)
        self.assertIn('overwrite', message)
        self.assertIn('Uninstall', message)


class SecondWindowsInstallGuardTests(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory(prefix='mbusb-476-')
        self.usb_mount = self.tmpdir.name
        os.makedirs(os.path.join(self.usb_mount, 'multibootusb'))
        self.old = (config.usb_mount, config.distro, config.image_path,
                    config.persistence)
        config.usb_mount = self.usb_mount
        config.distro = 'Windows'
        config.image_path = os.path.join(self.tmpdir.name, 'win10.iso')
        open(config.image_path, 'w').close()
        config.persistence = 0

    def tearDown(self):
        (config.usb_mount, config.distro, config.image_path,
         config.persistence) = self.old
        self.tmpdir.cleanup()

    def test_second_windows_iso_is_blocked_before_extraction(self):
        open(os.path.join(self.usb_mount, 'BOOTMGR'), 'w').close()
        with patch('scripts.install.iso_extract_full') as extract, \
             patch('scripts.install.log'):
            with self.assertRaises(RuntimeError) as cm:
                install.install_distro()
        self.assertIn('already contains a Windows installer',
                      str(cm.exception))
        extract.assert_not_called()
        self.assertFalse(os.path.exists(os.path.join(
            self.usb_mount, 'multibootusb', 'win10')))

    def test_first_windows_iso_still_extracts_to_usb_root(self):
        with patch('scripts.install.iso.iso_file_list',
                   MagicMock(return_value=[])), \
             patch('scripts.install.iso_extract_full') as extract, \
             patch('scripts.install.ensure_windows_bootmgfw') as ensure_mgfw, \
             patch('scripts.install.install_patch') as patch_install, \
             patch('scripts.install.log'):
            install.install_distro()
        extract.assert_called_once_with(config.image_path, self.usb_mount)
        ensure_mgfw.assert_called_once_with(self.usb_mount)
        patch_install.assert_called_once_with()

    def test_sources_boot_wim_blocks_second_windows_iso(self):
        os.makedirs(os.path.join(self.usb_mount, 'Sources'))
        open(os.path.join(self.usb_mount, 'Sources', 'Boot.wim'), 'w').close()
        with patch('scripts.install.iso_extract_full') as extract, \
             patch('scripts.install.log'):
            with self.assertRaises(RuntimeError):
                install.install_distro()
        extract.assert_not_called()


if __name__ == '__main__':
    unittest.main()
