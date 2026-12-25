import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import mbusb_gui


class UsbTargetInfoTests(unittest.TestCase):
    """#354/#470: the USB details tab shows free/total capacity."""

    def _update(self, details):
        fake = MagicMock()
        with patch.object(config, 'usb_disk', 'G:'), \
                patch.object(config, 'usb_details', details), \
                patch.object(config, 'usb_mount', ''), \
                patch.object(mbusb_gui.osdriver, 'usb_disk_desc',
                             return_value='G: (SanDisk Cruzer)'), \
                patch.object(mbusb_gui.persistence, 'max_disk_persistence',
                             return_value=0):
            mbusb_gui.AppGui.update_target_info(fake)
        return fake

    def test_free_and_total_size_are_shown_with_binary_units(self):
        details = {'size_total': 32 * 1024 ** 3,
                   'size_free': 12 * 1024 ** 3,
                   'mount_point': 'G:\\',
                   'vendor': 'SanDisk',
                   'model': 'Cruzer',
                   'devtype': 'disk',
                   'file_system': 'vfat'}
        fake = self._update(details)
        fake.ui.usb_size.setText.assert_called_once_with(
            'Free :: 12.0GiB / Total :: 32.0GiB')
        fake.ui.usb_dev.setText.assert_called_once_with('G: (SanDisk Cruzer)')
        fake.ui.usb_vendor.setText.assert_called_once_with('SanDisk')
        fake.ui.usb_model.setText.assert_called_once_with('Cruzer')
        fake.ui.usb_mount.setText.assert_called_once_with('G:\\')
        fake.ui.usb_type.setText.assert_called_once_with('disk')
        fake.ui.usb_fs.setText.assert_called_once_with('vfat')

    def test_missing_size_fields_show_unknown(self):
        fake = self._update({'mount_point': 'G:\\'})
        fake.ui.usb_size.setText.assert_called_once_with(
            'Free :: Unknown / Total :: Unknown')


if __name__ == '__main__':
    unittest.main()