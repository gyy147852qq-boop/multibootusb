import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import mbusb_cli
from scripts import mbusb_gui
from scripts import usb as usb_mod


class UnmountRemountedPartitionsTests(unittest.TestCase):
    """#171: partitions mounted by MultiBootUSB are unmounted on exit."""

    def setUp(self):
        self._saved = list(config.remounted_partitions)
        del config.remounted_partitions[:]

    def tearDown(self):
        config.remounted_partitions[:] = self._saved

    def test_unmounts_every_recorded_partition_and_clears_list(self):
        udisks = MagicMock()
        log = MagicMock()
        config.remounted_partitions.extend(['/dev/sdb1', '/dev/sdc1'])
        with patch.object(usb_mod, 'UDISKS', udisks, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(usb_mod.gen, 'log', log):
            usb_mod.unmount_remounted_partitions()
        self.assertEqual(
            [c[0][0] for c in udisks.unmount.call_args_list],
            ['/dev/sdb1', '/dev/sdc1'])
        self.assertEqual(config.remounted_partitions, [])
        logged = [str(c) for c in log.call_args_list]
        self.assertTrue(any('Unmounted /dev/sdb1' in l for l in logged))
        self.assertTrue(any('Unmounted /dev/sdc1' in l for l in logged))

    def test_failure_is_logged_and_remaining_partitions_continue(self):
        udisks = MagicMock()
        udisks.unmount.side_effect = [Exception('target is busy'), None]
        log = MagicMock()
        config.remounted_partitions.extend(['/dev/sdb1', '/dev/sdc1'])
        with patch.object(usb_mod, 'UDISKS', udisks, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(usb_mod.gen, 'log', log):
            usb_mod.unmount_remounted_partitions()  # must not raise
        self.assertEqual(udisks.unmount.call_count, 2)
        self.assertEqual(config.remounted_partitions, [])
        failure = [c for c in log.call_args_list
                   if 'Failed to unmount /dev/sdb1' in str(c)
                   and 'target is busy' in str(c)]
        self.assertTrue(failure)
        self.assertTrue(failure[0].kwargs.get('error'))
        self.assertTrue(any('Unmounted /dev/sdc1' in str(c)
                            for c in log.call_args_list))

    def test_empty_list_does_nothing(self):
        udisks = MagicMock()
        log = MagicMock()
        with patch.object(usb_mod, 'UDISKS', udisks, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(usb_mod.gen, 'log', log):
            usb_mod.unmount_remounted_partitions()
        udisks.unmount.assert_not_called()
        log.assert_not_called()
        self.assertEqual(config.remounted_partitions, [])

    def test_windows_without_udisks_backend_is_safe(self):
        config.remounted_partitions.append('/dev/sdb1')
        log = MagicMock()
        with patch.object(usb_mod, 'UDISKS', None, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Windows'), \
                patch.object(usb_mod.gen, 'log', log):
            usb_mod.unmount_remounted_partitions()  # must not raise
        self.assertEqual(config.remounted_partitions, [])
        self.assertTrue(any('Skipping unmount' in str(c)
                            for c in log.call_args_list))

    def test_repeated_calls_do_not_unmount_twice(self):
        udisks = MagicMock()
        config.remounted_partitions.append('/dev/sdb1')
        with patch.object(usb_mod, 'UDISKS', udisks, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(usb_mod.gen, 'log'):
            usb_mod.unmount_remounted_partitions()
            usb_mod.unmount_remounted_partitions()
        udisks.unmount.assert_called_once_with('/dev/sdb1')


class RegisterExitCleanupTests(unittest.TestCase):

    def test_registers_once_with_atexit(self):
        atexit_mock = MagicMock()
        with patch.object(usb_mod, '_exit_cleanup_registered', False), \
                patch.object(usb_mod, 'atexit', atexit_mock):
            usb_mod.register_exit_cleanup()
            usb_mod.register_exit_cleanup()
        atexit_mock.register.assert_called_once_with(
            usb_mod.unmount_remounted_partitions)


class GuiCloseEventCleanupTests(unittest.TestCase):

    def test_close_without_running_process_unmounts_then_accepts(self):
        event = MagicMock()
        cleanup = MagicMock()
        with patch.object(config, 'process_exist', None), \
                patch.object(usb_mod, 'unmount_remounted_partitions', cleanup):
            mbusb_gui.AppGui.closeEvent(object(), event)
        cleanup.assert_called_once_with()
        event.accept.assert_called_once_with()
        event.ignore.assert_not_called()

    def test_close_confirming_running_process_unmounts_before_exit(self):
        event = MagicMock()
        cleanup = MagicMock()
        with patch.object(config, 'process_exist', True), \
                patch.object(usb_mod, 'unmount_remounted_partitions', cleanup), \
                patch.object(mbusb_gui, 'log'), \
                patch.object(mbusb_gui.QtWidgets.QMessageBox, 'question',
                             return_value=mbusb_gui.QtWidgets.QMessageBox.Yes):
            with self.assertRaises(SystemExit) as cm:
                mbusb_gui.AppGui.closeEvent(object(), event)
        self.assertEqual(cm.exception.code, 0)
        cleanup.assert_called_once_with()
        event.accept.assert_called_once_with()

    def test_close_cancelled_does_not_unmount(self):
        event = MagicMock()
        cleanup = MagicMock()
        with patch.object(config, 'process_exist', True), \
                patch.object(usb_mod, 'unmount_remounted_partitions', cleanup), \
                patch.object(mbusb_gui, 'log'), \
                patch.object(mbusb_gui.QtWidgets.QMessageBox, 'question',
                             return_value=mbusb_gui.QtWidgets.QMessageBox.No):
            mbusb_gui.AppGui.closeEvent(object(), event)
        cleanup.assert_not_called()
        event.ignore.assert_called_once_with()


class CliExitCleanupTests(unittest.TestCase):

    def setUp(self):
        self._saved = list(config.remounted_partitions)
        del config.remounted_partitions[:]

    def tearDown(self):
        config.remounted_partitions[:] = self._saved

    def test_cli_dd_validation_exit_runs_cleanup(self):
        cleanup = MagicMock()
        with patch.object(config, 'usb_disk', '/dev/sdb1'), \
                patch('scripts.mbusb_cli.platform.system',
                      return_value='Linux'), \
                patch('scripts.mbusb_cli.log'), \
                patch.object(usb_mod, 'unmount_remounted_partitions', cleanup):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_dd()
        self.assertEqual(cm.exception.code, 2)
        cleanup.assert_called_once_with()

    def test_cli_normal_return_runs_cleanup(self):
        cleanup = MagicMock()
        with patch.object(config, 'usb_disk', 'G:'), \
                patch('scripts.mbusb_cli.install_distro_list',
                      return_value=None), \
                patch('scripts.mbusb_cli.log'), \
                patch.object(usb_mod, 'unmount_remounted_partitions', cleanup):
            mbusb_cli.cli_uninstall_distro()
        cleanup.assert_called_once_with()

    def test_cli_exit_unmounts_recorded_partitions(self):
        config.remounted_partitions.append('/dev/sdb1')
        udisks = MagicMock()
        with patch.object(usb_mod, 'UDISKS', udisks, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(config, 'usb_disk', 'G:'), \
                patch('scripts.mbusb_cli.install_distro_list',
                      return_value=None), \
                patch('scripts.mbusb_cli.log'):
            mbusb_cli.cli_uninstall_distro()
        udisks.unmount.assert_called_once_with('/dev/sdb1')
        self.assertEqual(config.remounted_partitions, [])


if __name__ == '__main__':
    unittest.main()