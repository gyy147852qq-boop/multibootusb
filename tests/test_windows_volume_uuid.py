import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import osdriver


def _fat32_boot_sector(serial):
    bs = bytearray(512)
    bs[67:71] = serial.to_bytes(4, 'little')
    return bytes(bs)


def _ntfs_boot_sector(serial):
    bs = bytearray(512)
    bs[0x48:0x50] = serial.to_bytes(8, 'little')
    return bytes(bs)


class WindowsVolumeUuidTests(unittest.TestCase):
    """#370: Windows volume UUIDs must keep leading zeroes and all NTFS bits.

    Inherited from upstream 674a06b (PR #371): wmi_get_volume_info_ex()
    reads the volume serial number straight from the boot sector instead of
    the 32-bit-truncating COM/WMI value and formats every byte with %02X.
    """

    def _volume_info(self, file_system, boot_sector, disk_index=1):
        partition = mock.MagicMock()
        partition.DiskIndex = disk_index
        partition.StartingOffset = '0'
        disk = mock.MagicMock()
        disk.FileSystem = file_system
        disk.VolumeName = ' USB '
        disk.DriveType = 2
        open_mock = mock.mock_open(read_data=boot_sector)
        with mock.patch.object(osdriver.platform, 'system',
                               return_value='Windows'), \
                mock.patch.object(osdriver, 'wmi_get_drive_info',
                                  return_value=(partition, disk)), \
                mock.patch('builtins.open', open_mock), \
                mock.patch.object(osdriver.shutil, 'disk_usage',
                                  return_value=(1000, 400, 600)):
            info = osdriver.wmi_get_volume_info_ex('E:')
        return info, open_mock

    def test_fat32_uuid_keeps_leading_zero_and_xxxx_xxxx_format(self):
        info, open_mock = self._volume_info(
            'FAT32', _fat32_boot_sector(0x01234567))
        self.assertEqual(info['uuid'], '0123-4567')
        self.assertRegex(info['uuid'], r'^[0-9A-F]{4}-[0-9A-F]{4}$')
        open_mock.assert_called_once_with('//./Physicaldrive1', 'rb')

    def test_fat32_uuid_all_zero_prefix_is_preserved(self):
        info, _ = self._volume_info(
            'FAT32', _fat32_boot_sector(0x0000ABCD))
        self.assertEqual(info['uuid'], '0000-ABCD')

    def test_fat32_uuid_single_zero_prefix_is_preserved(self):
        info, _ = self._volume_info(
            'FAT32', _fat32_boot_sector(0x00A1B2C3))
        self.assertEqual(info['uuid'], '00A1-B2C3')

    def test_ntfs_uuid_does_not_truncate_upper_32_bits(self):
        info, _ = self._volume_info(
            'NTFS', _ntfs_boot_sector(0x1A2B3C4D5E6F7081))
        self.assertEqual(info['uuid'], '1A2B3C4D5E6F7081')
        self.assertEqual(len(info['uuid']), 16)

    def test_ntfs_uuid_keeps_leading_zeroes(self):
        info, _ = self._volume_info(
            'NTFS', _ntfs_boot_sector(0x0000000012345678))
        self.assertEqual(info['uuid'], '0000000012345678')

    def test_unknown_filesystem_has_no_uuid(self):
        info, _ = self._volume_info('exFAT', b'\x00' * 512)
        self.assertIsNone(info['uuid'])


if __name__ == '__main__':
    unittest.main()