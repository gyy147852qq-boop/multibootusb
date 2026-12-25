"""Tests for refusing a second Windows ISO that would overwrite root files (#476)."""
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import install
from scripts import mbusb_cli
from scripts import mbusb_gui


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


class GuiWindowsConflictTests(unittest.TestCase):
    """The GUI create button must stop before starting the install thread."""

    def test_gui_blocks_second_windows_with_dialog(self):
        with tempfile.TemporaryDirectory(prefix='mbusb-476-gui-') as tmp:
            usb_mount = os.path.join(tmp, 'usb')
            os.makedirs(os.path.join(usb_mount, 'multibootusb'))
            os.makedirs(os.path.join(usb_mount, 'Sources'))
            with open(os.path.join(usb_mount, 'bootmgr'), 'w') as f:
                f.write('FIRST_WINDOWS_BOOTMGR')
            with open(os.path.join(usb_mount, 'Sources', 'Boot.wim'),
                      'w') as f:
                f.write('FIRST_WINDOWS_WIM')
            iso_path = os.path.join(tmp, 'win10_enterprise_x64.iso')
            open(iso_path, 'w').close()
            fake = MagicMock()
            fake.check_remount.return_value = True
            fake.ui.slider_persistence.value.return_value = 0
            info = MagicMock()
            question = MagicMock()
            details = {
                'mount_point': usb_mount, 'devtype': 'partition',
                'size_total': 16 * 1024 ** 3, 'size_used': 1024 ** 3,
                'size_free': 12 * 1024 ** 3, 'file_system': 'vfat',
                'vendor': 'Test', 'model': 'FakeUSB'}
            with patch.object(config, 'usb_disk', 'G:'), \
                 patch.object(config, 'usb_details', details), \
                 patch.object(config, 'usb_label', 'TESTUSB'), \
                 patch.object(config, 'usb_uuid', '1234-5678'), \
                 patch.object(config, 'usb_mount', usb_mount), \
                 patch.object(config, 'image_path', iso_path), \
                 patch.object(config, 'distro', 'Windows'), \
                 patch.object(config, 'persistence', 0), \
                 patch.object(mbusb_gui.QtWidgets.QMessageBox,
                              'information', info), \
                 patch.object(mbusb_gui.QtWidgets.QMessageBox,
                              'question', question), \
                 patch.object(mbusb_gui, 'log'):
                ret = mbusb_gui.AppGui.onCreateClick_impl(fake)
            self.assertIs(ret, False)
            info.assert_called_once()
            self.assertEqual(info.call_args.args[1],
                             'Windows installer already present')
            self.assertIn('overwrite', info.call_args.args[2])
            question.assert_not_called()
            fake.progress_thread_install.start.assert_not_called()
            with open(os.path.join(usb_mount, 'bootmgr')) as f:
                self.assertEqual(f.read(), 'FIRST_WINDOWS_BOOTMGR')
            with open(os.path.join(usb_mount, 'Sources', 'Boot.wim')) as f:
                self.assertEqual(f.read(), 'FIRST_WINDOWS_WIM')
            self.assertFalse(os.path.exists(os.path.join(
                usb_mount, 'multibootusb', 'win10_enterprise_x64')))


class CliWindowsConflictTests(unittest.TestCase):
    """The CLI must stop before starting install_progress and leaving USB untouched."""

    def test_cli_blocks_second_windows_before_install(self):
        with tempfile.TemporaryDirectory(prefix='mbusb-476-cli-') as tmp:
            usb_mount = os.path.join(tmp, 'usb')
            os.makedirs(os.path.join(usb_mount, 'multibootusb'))
            os.makedirs(os.path.join(usb_mount, 'sources'))
            with open(os.path.join(usb_mount, 'BOOTMGR'), 'w') as f:
                f.write('FIRST_WINDOWS_BOOTMGR')
            with open(os.path.join(usb_mount, 'sources', 'boot.wim'),
                      'w') as f:
                f.write('FIRST_WINDOWS_WIM')
            iso_path = os.path.join(tmp, 'win10_pro_x64.iso')
            open(iso_path, 'w').close()
            with patch.object(config, 'usb_mount', usb_mount), \
                 patch.object(config, 'usb_disk', 'G:'), \
                 patch.object(config, 'yes', True), \
                 patch.object(mbusb_cli, 'distro', return_value='Windows'), \
                 patch.object(mbusb_cli, 'size_not_enough',
                              return_value=False), \
                 patch.object(mbusb_cli, 'clean_iso_cfg_ext_dir'), \
                 patch.object(mbusb_cli, 'extract_cfg_file') as extract_cfg, \
                 patch.object(mbusb_cli, 'install_progress') as install_prog, \
                 patch.object(mbusb_cli, 'log') as cli_log:
                mbusb_cli.iso_install(iso_path)
            extract_cfg.assert_called_once_with(iso_path)
            install_prog.assert_not_called()
            logs = '\n'.join(str(c) for c in cli_log.call_args_list)
            self.assertIn('already contains a Windows installer', logs)
            with open(os.path.join(usb_mount, 'BOOTMGR')) as f:
                self.assertEqual(f.read(), 'FIRST_WINDOWS_BOOTMGR')
            with open(os.path.join(usb_mount, 'sources', 'boot.wim')) as f:
                self.assertEqual(f.read(), 'FIRST_WINDOWS_WIM')
            self.assertFalse(os.path.exists(os.path.join(
                usb_mount, 'multibootusb', 'win10_pro_x64')))


if __name__ == '__main__':
    unittest.main()
