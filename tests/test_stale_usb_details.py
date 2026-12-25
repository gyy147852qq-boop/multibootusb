import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import mbusb_gui
from scripts import persistence


class MaxDiskPersistenceTests(unittest.TestCase):
    """#548: missing or broken usb_details must yield 0 instead of crashing."""

    def test_empty_string_details_return_zero(self):
        log = MagicMock()
        with patch.object(config, 'usb_details', ''), \
                patch.object(config, 'usb_uuid', 'keep'), \
                patch.object(persistence.gen, 'log', log):
            self.assertEqual(persistence.max_disk_persistence('/dev/sda1'), 0)
            self.assertEqual(config.usb_uuid, 'keep')
        self.assertTrue(any('not available' in str(c)
                            for c in log.call_args_list))

    def test_none_and_non_dict_details_return_zero(self):
        for bad in (None, 'some string', ['x'], 42):
            log = MagicMock()
            with patch.object(config, 'usb_details', bad), \
                    patch.object(persistence.gen, 'log', log):
                self.assertEqual(
                    persistence.max_disk_persistence('/dev/sda1'), 0)
            self.assertTrue(any('not available' in str(c)
                                for c in log.call_args_list))

    def test_incomplete_details_return_zero_and_log_missing_keys(self):
        log = MagicMock()
        with patch.object(config, 'usb_details', {'uuid': '1234-5678'}), \
                patch.object(persistence.gen, 'log', log):
            self.assertEqual(persistence.max_disk_persistence('/dev/sda1'), 0)
        self.assertTrue(any('size_free' in str(c) and 'file_system' in str(c)
                            for c in log.call_args_list))

    def test_vfat_details_are_capped_at_four_gigabytes(self):
        details = {'uuid': '0123-4567', 'label': 'USB 64 G',
                   'size_free': 60 * 1024 ** 3, 'file_system': 'vfat'}
        log = MagicMock()
        with patch.object(config, 'usb_details', details), \
                patch.object(config, 'usb_uuid', ''), \
                patch.object(config, 'usb_label', ''), \
                patch.object(persistence.gen, 'log', log):
            got = persistence.max_disk_persistence('/dev/sda1')
            self.assertEqual(config.usb_uuid, '0123-4567')
            self.assertEqual(config.usb_label, 'USB 64 G')
        self.assertEqual(got, 4096 * 1024 * 1024)

    def test_ext4_details_use_free_size_and_respect_smaller_free(self):
        details = {'uuid': 'aaaa', 'label': 'L', 'size_free': 2 * 1024 ** 3,
                   'file_system': 'ext4'}
        with patch.object(config, 'usb_details', details), \
                patch.object(persistence.gen, 'log'):
            self.assertEqual(persistence.max_disk_persistence('/dev/sda1'),
                             2 * 1024 ** 3)


class GuiStaleSelectionTests(unittest.TestCase):
    """#548: failed device selection must clear stale state and not crash."""

    def test_combo_change_failure_clears_device_state(self):
        fake = MagicMock()
        fake.ui.combo_drives.currentText.return_value = '/dev/sda1'
        with patch.object(config, 'usb_disk', '/dev/sda1'), \
                patch.object(config, 'usb_details', {'old': 'details'}), \
                patch.object(config, 'imager_usb_disk', 'old'), \
                patch.object(mbusb_gui.osdriver, 'listbox_entry_to_device',
                             return_value='/dev/sda1'), \
                patch.object(mbusb_gui.usb, 'gpt_device',
                             side_effect=RuntimeError('parted failed')), \
                patch.object(mbusb_gui.QtWidgets.QMessageBox, 'critical'), \
                patch.object(mbusb_gui, 'log'):
            mbusb_gui.AppGui.onComboChange(fake)
        self.assertIsNone(config.usb_disk)
        self.assertEqual(config.usb_details, '')
        self.assertEqual(config.imager_usb_disk, [])
        fake.ui.combo_drives.setCurrentIndex.assert_called_once_with(0)

    def test_combo_change_no_device_clears_stale_details(self):
        fake = MagicMock()
        fake.ui.combo_drives.currentText.return_value = ''
        with patch.object(config, 'usb_details', {'old': 'details'}), \
                patch.object(mbusb_gui.osdriver, 'listbox_entry_to_device',
                             return_value=''), \
                patch.object(mbusb_gui, 'log'):
            mbusb_gui.AppGui.onComboChange(fake)
        self.assertEqual(config.usb_details, '')

    def test_install_without_device_details_reports_no_device(self):
        fake = MagicMock()
        info = MagicMock()
        for usb_disk, usb_details in ((None, ''), ('', ''),
                                      ('/dev/sda1', ''), ('/dev/sda1', None)):
            with patch.object(config, 'usb_disk', usb_disk), \
                    patch.object(config, 'usb_details', usb_details), \
                    patch.object(mbusb_gui.QtWidgets.QMessageBox,
                                 'information', info):
                self.assertIs(
                    mbusb_gui.AppGui.onCreateClick_impl(fake), False)
        self.assertTrue(all('No USB device found' in str(c)
                            for c in info.call_args_list))
        fake.ui_disable_controls.assert_not_called()


if __name__ == '__main__':
    unittest.main()