import inspect
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import mbusb_cli
from scripts import usb as usb_mod


class ReadInputTests(unittest.TestCase):

    def test_valid_integer_is_returned(self):
        with patch('builtins.input', return_value='2'):
            self.assertEqual(mbusb_cli.read_input_uninstall(), 2)

    def test_non_integer_is_reported_and_returns_false(self):
        log = MagicMock()
        with patch('builtins.input', return_value='abc'), \
                patch('scripts.mbusb_cli.log', log):
            self.assertFalse(mbusb_cli.read_input_uninstall())
        self.assertTrue(any('valid integer' in str(c)
                            for c in log.call_args_list))


class CliDdValidationTests(unittest.TestCase):
    """cli_dd() must refuse to write before imager is ever reached."""

    def test_missing_iso_path_is_rejected(self):
        missing = os.path.join(tempfile.gettempdir(), 'mbusb-no-such.iso')
        log = MagicMock()
        imager = MagicMock()
        with patch.object(config, 'image_path', missing), \
                patch.object(config, 'usb_disk', 'G:'), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Windows'), \
                patch('scripts.mbusb_cli.log', log), \
                patch('scripts.mbusb_cli.imager', imager):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_dd()
        self.assertEqual(cm.exception.code, 2)
        self.assertIn('does not exist', str(log.call_args_list))
        imager.dd_win.assert_not_called()
        imager.dd_linux.assert_not_called()

    def test_linux_partition_target_is_rejected(self):
        log = MagicMock()
        imager = MagicMock()
        with patch.object(config, 'image_path', 'whatever.iso'), \
                patch.object(config, 'usb_disk', '/dev/sdb1'), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Linux'), \
                patch('scripts.mbusb_cli.log', log), \
                patch('scripts.mbusb_cli.imager', imager):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_dd()
        self.assertEqual(cm.exception.code, 2)
        self.assertTrue(any('whole disk' in str(c)
                            for c in log.call_args_list))
        imager.dd_linux.assert_not_called()
        imager.dd_win.assert_not_called()

    def test_yes_flag_refuses_unattended_raw_write(self):
        log = MagicMock()
        imager = MagicMock()
        read_yes = MagicMock()
        with tempfile.NamedTemporaryFile(suffix='.iso') as iso_file, \
                patch.object(config, 'image_path', iso_file.name), \
                patch.object(config, 'usb_disk', 'G:'), \
                patch.object(config, 'yes', True), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Windows'), \
                patch('scripts.mbusb_cli.log', log), \
                patch('scripts.mbusb_cli.imager', imager), \
                patch('scripts.mbusb_cli.read_input_yes', read_yes):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_dd()
        self.assertEqual(cm.exception.code, 2)
        self.assertIn('not recommended', str(log.call_args_list))
        read_yes.assert_not_called()
        imager.dd_win.assert_not_called()
        imager.dd_linux.assert_not_called()

    def test_declining_confirmation_cancels_without_writing(self):
        log = MagicMock()
        imager = MagicMock()
        quote_mock = MagicMock(return_value='image.iso')
        with tempfile.NamedTemporaryFile(suffix='.iso') as iso_file, \
                patch.object(config, 'image_path', iso_file.name), \
                patch.object(config, 'usb_disk', 'G:'), \
                patch.object(config, 'yes', False), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Windows'), \
                patch('scripts.mbusb_cli.log', log), \
                patch('scripts.mbusb_cli.imager', imager), \
                patch('scripts.mbusb_cli.read_input_yes',
                      return_value=False), \
                patch('scripts.mbusb_cli.iso_basename',
                      return_value='image.iso'), \
                patch('scripts.mbusb_cli.iso_name',
                      return_value='image.iso'), \
                patch('scripts.mbusb_cli.quote', quote_mock):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_dd()
        self.assertEqual(cm.exception.code, 2)
        self.assertTrue(any('cancelled' in str(c)
                            for c in log.call_args_list))
        imager.dd_win.assert_not_called()
        imager.dd_linux.assert_not_called()


class CliSyslinuxValidationTests(unittest.TestCase):

    def test_windows_yes_installs_to_target_and_exits(self):
        log = MagicMock()
        syslinux_default = MagicMock(return_value=True)
        with patch.object(config, 'usb_disk', 'G:'), \
                patch.object(config, 'yes', True), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Windows'), \
                patch('scripts.mbusb_cli.usb.gpt_device') as gpt_device, \
                patch.object(mbusb_cli.syslinux, 'syslinux_default',
                             syslinux_default), \
                patch('scripts.mbusb_cli.log', log):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_install_syslinux()
        self.assertEqual(cm.exception.code, 0)
        gpt_device.assert_called_once_with('G:')
        syslinux_default.assert_called_once_with('G:')
        self.assertTrue(any('Skipping user input' in str(c)
                            for c in log.call_args_list))
        self.assertTrue(any('successfully installed' in str(c)
                            for c in log.call_args_list))

    def test_windows_yes_failure_exits_nonzero(self):
        log = MagicMock()
        syslinux_default = MagicMock(return_value=False)
        with patch.object(config, 'usb_disk', 'G:'), \
                patch.object(config, 'yes', True), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Windows'), \
                patch('scripts.mbusb_cli.usb.gpt_device'), \
                patch.object(mbusb_cli.syslinux, 'syslinux_default',
                             syslinux_default), \
                patch('scripts.mbusb_cli.log', log):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_install_syslinux()
        self.assertEqual(cm.exception.code, 1)
        self.assertTrue(any('Failed to install syslinux' in str(c)
                            for c in log.call_args_list))

    def test_declining_confirmation_does_not_install(self):
        log = MagicMock()
        syslinux_default = MagicMock()
        with patch.object(config, 'usb_disk', 'G:'), \
                patch.object(config, 'yes', False), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Windows'), \
                patch('scripts.mbusb_cli.usb.gpt_device'), \
                patch.object(mbusb_cli.syslinux, 'syslinux_default',
                             syslinux_default), \
                patch('scripts.mbusb_cli.log', log), \
                patch('scripts.mbusb_cli.read_input_yes',
                      return_value=False), \
                patch('scripts.mbusb_cli.quote', return_value='G:'):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_install_syslinux()
        self.assertEqual(cm.exception.code, 2)
        syslinux_default.assert_not_called()
        self.assertTrue(any('cancelled' in str(c)
                            for c in log.call_args_list))

    def test_linux_disk_without_partition_number_is_rejected(self):
        log = MagicMock()
        syslinux_default = MagicMock()
        with patch.object(config, 'usb_disk', '/dev/sdb'), \
                patch.object(config, 'yes', True), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Linux'), \
                patch('scripts.mbusb_cli.usb.gpt_device'), \
                patch.object(mbusb_cli.syslinux, 'syslinux_default',
                             syslinux_default), \
                patch('scripts.mbusb_cli.log', log):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_install_syslinux()
        self.assertEqual(cm.exception.code, 2)
        self.assertTrue(any('not a partition' in str(c)
                            for c in log.call_args_list))
        syslinux_default.assert_not_called()


class CliInstallValidationTests(unittest.TestCase):

    def test_invalid_partition_is_rejected_before_writing(self):
        log = MagicMock()
        with patch.object(config, 'usb_disk', 'Q:'), \
                patch.object(config, 'image_path', 'a.iso'), \
                patch.object(mbusb_cli.usb, 'is_block', return_value=False), \
                patch('scripts.mbusb_cli.log', log):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_install_distro()
        self.assertEqual(cm.exception.code, 1)
        self.assertTrue(any('not a valid device partition' in str(c)
                            for c in log.call_args_list))

    def test_unmounted_partition_is_reported(self):
        log = MagicMock()
        with patch.object(config, 'usb_disk', 'G:'), \
                patch.object(config, 'image_path', 'a.iso'), \
                patch.object(mbusb_cli.usb, 'is_block', return_value=True), \
                patch('scripts.mbusb_cli.details',
                      side_effect=usb_mod.PartitionNotMounted('G:')), \
                patch('scripts.mbusb_cli.log', log):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_install_distro()
        self.assertEqual(cm.exception.code, 1)
        self.assertTrue(any('Partition is not mounted' in str(c)
                            for c in log.call_args_list))


class CliUninstallTests(unittest.TestCase):

    def test_uninstall_helpers_are_defined(self):
        # #409: the CLI used to call an undefined unin_distro() helper.
        self.assertTrue(callable(mbusb_cli.cli_uninstall_distro))
        source = inspect.getsource(mbusb_cli)
        self.assertNotRegex(source, r'\bunin_distro\b')
        self.assertIn('do_uninstall_distro(', source)

    def test_no_installed_distro_is_reported(self):
        log = MagicMock()
        with patch.object(config, 'usb_disk', 'G:'), \
                patch('scripts.mbusb_cli.install_distro_list',
                      return_value=None), \
                patch('scripts.mbusb_cli.log', log):
            mbusb_cli.cli_uninstall_distro()
        self.assertTrue(any('No distro installed on G:' in str(c)
                            for c in log.call_args_list))

    def test_selected_distro_is_passed_to_uninstaller(self):
        log = MagicMock()
        uninstaller = MagicMock()
        with patch.object(config, 'usb_disk', 'G:'), \
                patch.object(config, 'uninstall_distro_dir_name', ''), \
                patch('scripts.mbusb_cli.install_distro_list',
                      return_value=['ubuntu-24.04', 'arch']), \
                patch('scripts.mbusb_cli.read_input_uninstall',
                      return_value=1), \
                patch('scripts.mbusb_cli.do_uninstall_distro', uninstaller), \
                patch('scripts.mbusb_cli.log', log):
            mbusb_cli.cli_uninstall_distro()
            self.assertEqual(config.uninstall_distro_dir_name, 'arch')
        uninstaller.assert_called_once_with('arch', 'arch')

    def test_invalid_selection_runs_nothing(self):
        log = MagicMock()
        uninstaller = MagicMock()
        with patch.object(config, 'usb_disk', 'G:'), \
                patch('scripts.mbusb_cli.install_distro_list',
                      return_value=['ubuntu-24.04']), \
                patch('scripts.mbusb_cli.read_input_uninstall',
                      return_value=False), \
                patch('scripts.mbusb_cli.do_uninstall_distro', uninstaller), \
                patch('scripts.mbusb_cli.log', log):
            mbusb_cli.cli_uninstall_distro()
        uninstaller.assert_not_called()


if __name__ == '__main__':
    unittest.main()