import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import mbusb_gui
from scripts import usb as usb_mod

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class UnmountAndEjectLinuxTests(unittest.TestCase):
    """#356: unmount a USB partition and power the device off (Linux)."""

    def setUp(self):
        self._saved = list(config.remounted_partitions)
        del config.remounted_partitions[:]

    def tearDown(self):
        config.remounted_partitions[:] = self._saved

    def test_mounted_partition_is_unmounted_then_ejected(self):
        udisks_backend = MagicMock()
        log = MagicMock()
        config.remounted_partitions.append('/dev/sdb1')
        with patch.object(usb_mod, 'UDISKS', udisks_backend, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(usb_mod.udisks, 'node_mountpoint',
                             return_value='/media/user/USB'), \
                patch.object(usb_mod.gen, 'log', log):
            self.assertTrue(usb_mod.unmount_and_eject('/dev/sdb1'))
        udisks_backend.unmount.assert_called_once_with('/dev/sdb1')
        udisks_backend.eject.assert_called_once_with('/dev/sdb1')
        # The exit cleanup (#171) must not unmount it a second time.
        self.assertNotIn('/dev/sdb1', config.remounted_partitions)

    def test_unmounted_partition_is_only_ejected(self):
        udisks_backend = MagicMock()
        with patch.object(usb_mod, 'UDISKS', udisks_backend, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(usb_mod.udisks, 'node_mountpoint',
                             return_value=None), \
                patch.object(usb_mod.gen, 'log'):
            self.assertTrue(usb_mod.unmount_and_eject('/dev/sdb1'))
        udisks_backend.unmount.assert_not_called()
        udisks_backend.eject.assert_called_once_with('/dev/sdb1')

    def test_unmount_failure_is_logged_and_not_ejected(self):
        udisks_backend = MagicMock()
        udisks_backend.unmount.side_effect = Exception('target is busy')
        log = MagicMock()
        with patch.object(usb_mod, 'UDISKS', udisks_backend, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(usb_mod.udisks, 'node_mountpoint',
                             return_value='/media/user/USB'), \
                patch.object(usb_mod.gen, 'log', log):
            self.assertFalse(usb_mod.unmount_and_eject('/dev/sdb1'))
        udisks_backend.eject.assert_not_called()
        self.assertTrue(any('Failed to unmount /dev/sdb1' in str(c)
                            and 'target is busy' in str(c)
                            and c.kwargs.get('error')
                            for c in log.call_args_list))

    def test_power_off_failure_still_reports_the_unmount(self):
        udisks_backend = MagicMock()
        udisks_backend.eject.side_effect = Exception('not ejectable')
        log = MagicMock()
        with patch.object(usb_mod, 'UDISKS', udisks_backend, create=True), \
                patch.object(usb_mod.platform, 'system', return_value='Linux'), \
                patch.object(usb_mod.udisks, 'node_mountpoint',
                             return_value='/media/user/USB'), \
                patch.object(usb_mod.gen, 'log', log):
            self.assertTrue(usb_mod.unmount_and_eject('/dev/sdb1'))
        self.assertTrue(any('Could not power off /dev/sdb1' in str(c)
                            and 'not ejectable' in str(c)
                            for c in log.call_args_list))


class UnmountAndEjectOtherPlatformTests(unittest.TestCase):

    def test_empty_device_returns_false(self):
        for value in ('', None):
            self.assertFalse(usb_mod.unmount_and_eject(value))

    def test_unsupported_platform_is_logged(self):
        log = MagicMock()
        with patch.object(usb_mod.platform, 'system', return_value='Darwin'), \
                patch.object(usb_mod.gen, 'log', log):
            self.assertFalse(usb_mod.unmount_and_eject('/dev/sdb1'))
        self.assertTrue(any('not supported on Darwin' in str(c)
                            and c.kwargs.get('error')
                            for c in log.call_args_list))

    def _win32_modules(self, item):
        namespace = MagicMock()
        namespace.Items.return_value = [item]
        client = MagicMock()
        client.Dispatch.return_value.Namespace.return_value = namespace
        win32com = MagicMock()
        win32com.client = client
        return win32com, client, namespace

    def test_windows_localised_eject_verb_is_used(self):
        item = MagicMock()
        item.Path = 'G:\\'
        verb = MagicMock()
        verb.Name = '\u5f39\u51fa(&J)'
        item.Verbs.return_value = [verb]
        win32com, client, namespace = self._win32_modules(item)
        with patch.dict(sys.modules, {'win32com': win32com,
                                      'win32com.client': client}):
            usb_mod.win32_eject_volume('G:')
        client.Dispatch.assert_called_once_with('Shell.Application')
        namespace.Items.assert_called_once_with()
        verb.DoIt.assert_called_once_with()
        item.InvokeVerb.assert_not_called()

    def test_windows_english_eject_verb_is_used(self):
        item = MagicMock()
        item.Path = 'g:\\'
        verb = MagicMock()
        verb.Name = 'Eject'
        item.Verbs.return_value = [verb]
        win32com, client, _ns = self._win32_modules(item)
        with patch.dict(sys.modules, {'win32com': win32com,
                                      'win32com.client': client}):
            usb_mod.win32_eject_volume('G:')
        verb.DoIt.assert_called_once_with()

    def test_windows_eject_verb_fallback(self):
        item = MagicMock()
        item.Path = 'G:\\'
        other = MagicMock()
        other.Name = 'Copy'
        item.Verbs.return_value = [other]
        win32com, client, _ns = self._win32_modules(item)
        with patch.dict(sys.modules, {'win32com': win32com,
                                      'win32com.client': client}):
            usb_mod.win32_eject_volume('G:')
        other.DoIt.assert_not_called()
        item.InvokeVerb.assert_called_once_with('Eject')

    def test_windows_missing_volume_raises(self):
        item = MagicMock()
        item.Path = 'E:\\'
        win32com, client, _ns = self._win32_modules(item)
        with patch.dict(sys.modules, {'win32com': win32com,
                                      'win32com.client': client}):
            with self.assertRaises(EnvironmentError):
                usb_mod.win32_eject_volume('G:')

    def test_windows_failure_is_logged_and_returns_false(self):
        log = MagicMock()
        with patch.object(usb_mod.platform, 'system', return_value='Windows'), \
                patch.object(usb_mod, 'win32_eject_volume',
                             side_effect=EnvironmentError('boom')), \
                patch.object(usb_mod.gen, 'log', log):
            self.assertFalse(usb_mod.unmount_and_eject('G:'))
        self.assertTrue(any('Failed to eject G:' in str(c)
                            and 'boom' in str(c)
                            and c.kwargs.get('error')
                            for c in log.call_args_list))

    def test_windows_success_calls_eject_helper(self):
        eject = MagicMock()
        with patch.object(usb_mod.platform, 'system', return_value='Windows'), \
                patch.object(usb_mod, 'win32_eject_volume', eject), \
                patch.object(usb_mod.gen, 'log'):
            self.assertTrue(usb_mod.unmount_and_eject('G:'))
        eject.assert_called_once_with('G:')


class GuiUnmountClickTests(unittest.TestCase):
    """#356: the GUI exposes an Unmount USB button."""

    DEFAULT_DETAILS = {'mount_point': '/media/user/USB',
                       'devtype': 'partition'}

    def _call(self, usb_disk='/dev/sdb1', usb_details=DEFAULT_DETAILS,
              process_exist=None, question_answer=None, unmount_result=True):
        fake = MagicMock()
        if question_answer is None:
            question_answer = mbusb_gui.QtWidgets.QMessageBox.Yes
        info = MagicMock()
        warn = MagicMock()
        question = MagicMock(return_value=question_answer)
        unmount = MagicMock(return_value=unmount_result)
        log = MagicMock()
        with patch.object(config, 'usb_disk', usb_disk), \
                patch.object(config, 'usb_details', usb_details), \
                patch.object(config, 'process_exist', process_exist), \
                patch.object(mbusb_gui.osdriver, 'usb_disk_desc',
                             return_value='/dev/sdb1 (SanDisk)'), \
                patch.object(mbusb_gui.usb, 'unmount_and_eject', unmount), \
                patch.object(mbusb_gui.QtWidgets.QMessageBox, 'information', info), \
                patch.object(mbusb_gui.QtWidgets.QMessageBox, 'warning', warn), \
                patch.object(mbusb_gui.QtWidgets.QMessageBox, 'question', question), \
                patch.object(mbusb_gui, 'log', log):
            mbusb_gui.AppGui.onUnmountClick(fake)
        return fake, info, warn, question, unmount, log

    def test_no_device_reports_and_does_nothing(self):
        for disk, details in ((None, ''), ('', ''), ('/dev/sdb1', ''),
                              ('/dev/sdb1', None)):
            fake, info, warn, question, unmount, _log = self._call(
                usb_disk=disk, usb_details=details)
            question.assert_not_called()
            unmount.assert_not_called()
            self.assertTrue(any('No USB device selected' in str(c)
                                for c in info.call_args_list))

    def test_running_process_blocks_unmount(self):
        fake, info, warn, question, unmount, _log = self._call(
            process_exist=True)
        question.assert_not_called()
        unmount.assert_not_called()
        self.assertTrue(any('process is still running' in str(c)
                            for c in info.call_args_list))

    def test_cancelled_confirmation_does_not_unmount(self):
        fake, info, warn, question, unmount, _log = self._call(
            question_answer=mbusb_gui.QtWidgets.QMessageBox.No)
        question.assert_called_once()
        unmount.assert_not_called()
        warn.assert_not_called()
        fake.ui.combo_drives.setCurrentIndex.assert_not_called()

    def test_successful_unmount_reports_and_clears_selection(self):
        fake, info, warn, question, unmount, log = self._call()
        unmount.assert_called_once_with('/dev/sdb1')
        warn.assert_not_called()
        self.assertTrue(any('can be removed safely' in str(c)
                            for c in info.call_args_list))
        fake.ui.combo_drives.setCurrentIndex.assert_called_once_with(-1)
        log.assert_called_once()

    def test_failed_unmount_warns_and_keeps_selection(self):
        fake, info, warn, question, unmount, log = self._call(
            unmount_result=False)
        unmount.assert_called_once_with('/dev/sdb1')
        self.assertTrue(any('Could not unmount /dev/sdb1 (SanDisk)' in str(c)
                            for c in warn.call_args_list))
        fake.ui.combo_drives.setCurrentIndex.assert_not_called()
        log.assert_not_called()


class UnmountButtonIsWiredTests(unittest.TestCase):

    def test_ui_definition_generated_module_and_signal_match(self):
        def read(rel):
            with open(os.path.join(REPO, *rel.split('/')),
                      encoding='utf-8') as f:
                return f.read()
        ui_text = read('scripts/gui/multibootusb.ui')
        ui_py = read('scripts/gui/ui_multibootusb.py')
        gui_py = read('scripts/mbusb_gui.py')
        self.assertIn('name="button_unmount_disk"', ui_text)
        self.assertIn('self.button_unmount_disk = QtWidgets.QPushButton(', ui_py)
        self.assertIn('self.button_unmount_disk.setText(', ui_py)
        self.assertIn('self.ui.button_unmount_disk.clicked.connect('
                      'self.onUnmountClick)', gui_py)
        self.assertIn('def onUnmountClick(self):', gui_py)


if __name__ == '__main__':
    unittest.main()