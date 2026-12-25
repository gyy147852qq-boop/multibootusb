import os
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import osdriver
from scripts import usb


class WindowsPhysicalDrivePathTests(unittest.TestCase):
    r"""#372: raw ISO writing/booting on Windows goes through PhysicalDriveN.

    Inherited from upstream 5b496c3 (write to \\.\PhysicalDriveN instead of
    \\.\X:), 3753f20 (Windows.add_dd_args defined) and 30128a7 (list raw
    physical disks on Windows and lock the physical drive when dd-ing).
    """

    def test_physical_disk_returns_physicaldrive_path_for_index(self):
        self.assertEqual(osdriver.Windows().physical_disk(3),
                         '\\\\.\\physicaldrive3')

    def test_physical_disk_resolves_drive_letter(self):
        with mock.patch.object(osdriver, 'get_physical_disk_number',
                               return_value=2) as gpn:
            self.assertEqual(osdriver.Windows().physical_disk('E:'),
                             '\\\\.\\physicaldrive2')
        gpn.assert_called_once_with('E:')

    def test_windows_has_dd_add_args(self):
        cmd = ['dd.exe', 'if=in', 'of=out']
        self.assertIsNone(
            osdriver.Windows().dd_add_args(cmd, 'in', 'out', 512, 1))
        self.assertEqual(cmd, ['dd.exe', 'if=in', 'of=out'])

    def test_listbox_roundtrip_for_physical_disk_and_volume(self):
        pdrive = types.SimpleNamespace(Index=0, Model='SanDisk')
        volume = types.SimpleNamespace(DeviceID='E:')
        self.assertEqual(
            osdriver.win_physicaldrive_to_listbox_entry(pdrive), '0:SanDisk')
        self.assertEqual(
            osdriver.win_volume_to_listbox_entry(volume), 'E:')
        win = osdriver.Windows()
        self.assertEqual(win.listbox_entry_to_device('0:SanDisk'), 0)
        self.assertEqual(win.listbox_entry_to_device('E:'), 'E:')

    def test_list_devices_shows_raw_physical_disk_without_volumes(self):
        pdrive = types.SimpleNamespace(
            Index=0, Model='SanDisk', MediaType='Removable Media')
        with mock.patch.object(usb.platform, 'system',
                               return_value='Windows'), \
                mock.patch.object(usb.osdriver, 'wmi_get_volume_info_all',
                                  return_value={}), \
                mock.patch.object(usb.osdriver,
                                  'wmi_get_physicaldrive_info_all',
                                  return_value=[pdrive]):
            self.assertEqual(usb.list_devices(), ['0:SanDisk'])

    def test_dd_iso_image_opens_and_locks_physicaldrive_handle(self):
        handle = mock.MagicMock()
        handle.__enter__.return_value = handle
        handle.CopyFrom.side_effect = (
            lambda input_, progress: progress(25.0))
        win32 = mock.MagicMock()
        win32.openHandle.return_value = handle
        updates = []
        with mock.patch.object(osdriver, 'win32', win32, create=True), \
                mock.patch.object(osdriver.time, 'sleep'), \
                mock.patch.object(osdriver.os.path, 'getsize',
                                  return_value=100), \
                mock.patch.object(osdriver, 'wmi_get_volume_info_on',
                                  return_value=[]), \
                mock.patch.object(osdriver, 'log'):
            osdriver.Windows().dd_iso_image(
                '/tmp/test.iso', 3, updates.append, lambda text: None)
        win32.ZapPhysicalDrive.assert_called_once()
        self.assertEqual(win32.openHandle.call_args[0][0],
                         '\\\\.\\PhysicalDrive3')
        handle.LockPhysicalDrive.assert_called_once_with()
        handle.CopyFrom.assert_called_once()
        self.assertEqual(updates, [25.0])


if __name__ == '__main__':
    unittest.main()