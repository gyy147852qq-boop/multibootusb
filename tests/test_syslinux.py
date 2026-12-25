import inspect
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import mbusb_cli
from scripts import mbusb_gui
from scripts import syslinux
from scripts import usb as usb_mod


class UsbDetailsLinuxFallbackTests(unittest.TestCase):
    """usb.details() on Linux must fall back to udisks2 when udev gives None."""

    def test_falls_back_to_udisks2_when_udev_returns_none(self):
        with patch('scripts.usb.platform.system', return_value='Linux'), \
                patch.object(usb_mod, 'details_udev', return_value=None), \
                patch.object(usb_mod, 'details_udisks2',
                             return_value={'file_system': 'vfat'}) as udisks:
            self.assertEqual(usb_mod.details('/dev/sdb1'),
                             {'file_system': 'vfat'})
        udisks.assert_called_once_with('/dev/sdb1')

    def test_falls_back_to_udisks2_when_udev_raises(self):
        with patch('scripts.usb.platform.system', return_value='Linux'), \
                patch.object(usb_mod, 'details_udev',
                             side_effect=RuntimeError('pyudev missing')), \
                patch.object(usb_mod, 'details_udisks2',
                             return_value={'file_system': 'vfat'}) as udisks:
            self.assertEqual(usb_mod.details('/dev/sdb1'),
                             {'file_system': 'vfat'})
        udisks.assert_called_once_with('/dev/sdb1')

    def test_udisks2_is_not_called_when_udev_succeeds(self):
        expected = {'file_system': 'vfat'}
        with patch('scripts.usb.platform.system', return_value='Linux'), \
                patch.object(usb_mod, 'details_udev', return_value=expected), \
                patch.object(usb_mod, 'details_udisks2') as udisks:
            self.assertEqual(usb_mod.details('/dev/sdb1'), expected)
        udisks.assert_not_called()

    def test_partition_not_mounted_from_udisks2_propagates(self):
        with patch('scripts.usb.platform.system', return_value='Linux'), \
                patch.object(usb_mod, 'details_udev', return_value=None), \
                patch.object(usb_mod, 'details_udisks2',
                             side_effect=usb_mod.PartitionNotMounted('/dev/sdb1')):
            with self.assertRaises(usb_mod.PartitionNotMounted):
                usb_mod.details('/dev/sdb1')

    def test_returns_none_when_both_backends_fail(self):
        with patch('scripts.usb.platform.system', return_value='Linux'):
            with patch.object(usb_mod, 'details_udev', return_value=None), \
                    patch.object(usb_mod, 'details_udisks2',
                                 side_effect=RuntimeError('dbus error')):
                self.assertIsNone(usb_mod.details('/dev/sdb1'))

class SyslinuxMissingDetailsTests(unittest.TestCase):
    """#517: a device whose details can not be read must not crash syslinux."""

    def test_syslinux_default_returns_false_without_details(self):
        log = MagicMock()
        with patch.object(config, 'usb_disk', '/dev/sda1'), \
                patch.object(syslinux.usb, 'details', return_value=None), \
                patch.object(syslinux, 'log', log):
            self.assertIs(syslinux.syslinux_default('/dev/sda1'), False)
        self.assertTrue(any('Could not read details' in str(c)
                            for c in log.call_args_list))

    def test_syslinux_distro_dir_returns_false_without_details(self):
        log = MagicMock()
        isolinux_bin_dir = MagicMock()
        with patch.object(config, 'usb_disk', '/dev/sda1'), \
                patch.object(syslinux.usb, 'details', return_value=None), \
                patch.object(syslinux, 'log', log), \
                patch.object(syslinux, 'isolinux_bin_dir',
                             isolinux_bin_dir):
            self.assertIs(syslinux.syslinux_distro_dir(
                '/dev/sda1', 'foo.iso', 'ubuntu'), False)
        isolinux_bin_dir.assert_not_called()
        self.assertTrue(any('Could not read details' in str(c)
                            for c in log.call_args_list))

    def test_details_exception_is_reported_and_returns_false(self):
        log = MagicMock()
        with patch.object(config, 'usb_disk', '/dev/sda1'), \
                patch.object(syslinux.usb, 'details',
                             side_effect=OSError('device gone')), \
                patch.object(syslinux, 'log', log):
            self.assertIs(syslinux.syslinux_default('/dev/sda1'), False)
        self.assertTrue(any('device gone' in str(c)
                            for c in log.call_args_list))
        self.assertTrue(any('Could not read details' in str(c)
                            for c in log.call_args_list))


class MissingMbrResourceTests(unittest.TestCase):
    """#525/#486: missing MBR resources must not crash syslinux_default."""

    def test_get_mbr_bin_path_returns_false_when_mbr_bin_missing(self):
        with patch.object(config, 'usb_gpt', False), \
                patch.object(syslinux, 'resource_path', return_value=None), \
                patch.object(syslinux, 'log'):
            self.assertIs(syslinux.get_mbr_bin_path('/dev/sdb1'), False)

    def test_get_mbr_bin_path_returns_false_when_gptmbr_bin_missing(self):
        with patch.object(config, 'usb_gpt', True), \
                patch.object(syslinux, 'resource_path', return_value=None), \
                patch.object(syslinux, 'log'):
            self.assertIs(syslinux.get_mbr_bin_path('/dev/sdb1'), False)

    def test_get_mbr_bin_path_returns_resource_when_present(self):
        with patch.object(config, 'usb_gpt', False), \
                patch.object(syslinux, 'resource_path',
                             return_value='/usr/share/multibootusb/data/tools/mbr.bin'), \
                patch.object(syslinux, 'log'):
            self.assertEqual(syslinux.get_mbr_bin_path('/dev/sdb1'),
                             '/usr/share/multibootusb/data/tools/mbr.bin')

    def test_syslinux_default_returns_false_when_mbr_bin_missing(self):
        log = MagicMock()
        details = {'file_system': 'FAT32', 'mount_point': tempfile.gettempdir()}
        with patch.object(config, 'usb_disk', '/dev/sda1'), \
                patch.object(syslinux, '_usb_details', return_value=details), \
                patch.object(syslinux, 'get_mbr_bin_path', return_value=False), \
                patch.object(syslinux, 'linux_install_default_bootsector') as bootsector, \
                patch.object(syslinux, 'log', log):
            self.assertIs(syslinux.syslinux_default('/dev/sda1'), False)
        bootsector.assert_not_called()
        self.assertTrue(any('MBR binary' in str(c)
                            for c in log.call_args_list))

    def test_module_does_not_resolve_removed_windows_tools(self):
        # Importing the module used to look up gdisk.exe (not shipped on
        # Linux) and an unused mbr.bin, logging "Could not find resource" on
        # every start (#486, #525).
        source = inspect.getsource(syslinux)
        self.assertNotIn('gdisk', source)
        self.assertFalse(hasattr(syslinux, 'win_gdisk'))
        self.assertFalse(hasattr(syslinux, 'mbr_bin'))


class GuiInstallAbortTests(unittest.TestCase):
    """install_syslinux_impl() must not report success when syslinux failed."""

    def test_failed_distro_syslinux_raises_before_default(self):
        fake = MagicMock()
        with patch.object(mbusb_gui, 'syslinux_distro_dir',
                          return_value=False), \
                patch.object(mbusb_gui, 'syslinux_default') as default, \
                patch.object(mbusb_gui, 'replace_grub_binary') as grub:
            with self.assertRaises(RuntimeError) as cm:
                mbusb_gui.AppGui.install_syslinux_impl(fake)
        self.assertIn('may have been removed', str(cm.exception))
        default.assert_not_called()
        grub.assert_not_called()

    def test_failed_default_syslinux_raises(self):
        fake = MagicMock()
        with patch.object(mbusb_gui, 'syslinux_distro_dir',
                          return_value=None), \
                patch.object(mbusb_gui, 'syslinux_default',
                             return_value=False), \
                patch.object(mbusb_gui, 'replace_grub_binary') as grub, \
                patch.object(mbusb_gui, 'update_distro_cfg_files') as cfg:
            with self.assertRaises(RuntimeError) as cm:
                mbusb_gui.AppGui.install_syslinux_impl(fake)
        self.assertIn('may have been removed', str(cm.exception))
        grub.assert_not_called()
        cfg.assert_not_called()

    def test_successful_install_still_finishes(self):
        fake = MagicMock()
        with patch.object(mbusb_gui, 'syslinux_distro_dir',
                          return_value=None), \
                patch.object(mbusb_gui, 'syslinux_default',
                             return_value=True), \
                patch.object(mbusb_gui, 'replace_grub_binary') as grub, \
                patch.object(mbusb_gui, 'update_distro_cfg_files') as cfg, \
                patch.object(mbusb_gui, 'iso_name', return_value='x.iso'), \
                patch.object(mbusb_gui, 'log'), \
                patch.object(mbusb_gui.QtWidgets.QMessageBox,
                             'information'):
            mbusb_gui.AppGui.install_syslinux_impl(fake)
        grub.assert_called_once_with()
        cfg.assert_called_once()

class CliMissingDetailsTests(unittest.TestCase):
    """cli_install_distro() must exit cleanly when details are unavailable."""

    def test_install_distro_aborts_without_details(self):
        log = MagicMock()
        with patch.object(config, 'usb_disk', '/dev/sdb1'), \
                patch.object(mbusb_cli.usb, 'is_block', return_value=True), \
                patch.object(mbusb_cli, 'details', return_value=None), \
                patch.object(mbusb_cli, 'log', log):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_install_distro()
        self.assertEqual(cm.exception.code, 1)
        self.assertTrue(any('Could not read details' in str(c)
                            for c in log.call_args_list))


if __name__ == '__main__':
    unittest.main()
