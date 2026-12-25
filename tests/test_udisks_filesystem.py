import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import mbusb_cli
from scripts import udisks
from scripts import usb as usb_mod


class FakeDBusError(Exception):
    """Minimal stand-in for dbus.exceptions.DBusException."""

    def __init__(self, name, message):
        self._dbus_error_name = name
        super(FakeDBusError, self).__init__(message)


UNKNOWN_METHOD = 'org.freedesktop.DBus.Error.UnknownMethod'
INVALID_ARGS = 'org.freedesktop.DBus.Error.InvalidArgs'
NO_IFACE_MSG = (
    "No such interface 'org.freedesktop.UDisks2.Filesystem' on object "
    "at path /org/freedesktop/UDisks2/block_devices/vdc1")


def make_udisks2(id_usage='filesystem', mount_result='/media/usb',
                 mount_error=None, get_error=None):
    obj = udisks.UDisks2.__new__(udisks.UDisks2)
    device = MagicMock()
    if get_error is not None:
        device.Get.side_effect = get_error
    else:
        device.Get.return_value = id_usage
    if mount_error is None:
        device.Mount.return_value = mount_result
    else:
        device.Mount.side_effect = mount_error
    obj.device = MagicMock(return_value=device)
    return obj, device


class IsMissingFilesystemErrorTests(unittest.TestCase):

    def test_detects_missing_interface_errors(self):
        for name in (UNKNOWN_METHOD, INVALID_ARGS,
                     'org.freedesktop.DBus.Error.UnknownObject'):
            self.assertTrue(udisks.is_missing_filesystem_error(
                FakeDBusError(name, NO_IFACE_MSG)))

    def test_ignores_other_errors(self):
        self.assertFalse(udisks.is_missing_filesystem_error(
            FakeDBusError('org.freedesktop.DBus.Error.UnknownMethod',
                          'Unknown method Foo')))
        self.assertFalse(udisks.is_missing_filesystem_error(
            FakeDBusError('org.freedesktop.UDisks2.Error.NotAuthorized',
                          NO_IFACE_MSG)))
        self.assertFalse(udisks.is_missing_filesystem_error(
            RuntimeError(NO_IFACE_MSG)))


class UDisks2MountTests(unittest.TestCase):
    """#442: unformatted partitions raise NoFileSystem, never a raw dbus error."""

    def mount(self, obj, remounted=None):
        with patch.object(udisks, 'node_mountpoint', return_value=None):
            return obj.mount('/dev/vdc1', remounted)

    def test_already_mounted_device_is_returned_without_dbus(self):
        obj, device = make_udisks2()
        with patch.object(udisks, 'node_mountpoint',
                          return_value='/media/usb'):
            self.assertEqual(obj.mount('/dev/vdc1'), '/media/usb')
        obj.device.assert_not_called()
        device.Mount.assert_not_called()

    def test_partition_without_filesystem_raises_no_filesystem(self):
        obj, device = make_udisks2(id_usage='')
        with self.assertRaises(udisks.NoFileSystem) as cm:
            self.mount(obj)
        self.assertIn('/dev/vdc1', str(cm.exception))
        device.Mount.assert_not_called()

    def test_other_id_usage_raises_no_filesystem(self):
        for usage in ('', 'partition-table', 'crypto', 'other'):
            obj, device = make_udisks2(id_usage=usage)
            with self.assertRaises(udisks.NoFileSystem):
                self.mount(obj)
            device.Mount.assert_not_called()

    def test_missing_filesystem_interface_error_is_translated(self):
        for name in (UNKNOWN_METHOD, INVALID_ARGS):
            obj, device = make_udisks2(
                mount_error=FakeDBusError(name, NO_IFACE_MSG))
            with self.assertRaises(udisks.NoFileSystem):
                self.mount(obj)

    def test_other_dbus_errors_are_not_translated(self):
        err = FakeDBusError('org.freedesktop.UDisks2.Error.NotAuthorized',
                            'Not authorized to perform operation')
        obj, device = make_udisks2(mount_error=err)
        with self.assertRaises(FakeDBusError) as cm:
            self.mount(obj)
        self.assertIs(cm.exception, err)

    def test_unreadable_id_usage_still_attempts_mount(self):
        obj, device = make_udisks2(
            get_error=FakeDBusError(UNKNOWN_METHOD, 'No such property'))
        self.assertEqual(self.mount(obj), '/media/usb')
        device.Mount.assert_called_once()

    def test_filesystem_device_is_mounted_and_reported(self):
        obj, device = make_udisks2()
        remounted = []
        self.assertEqual(self.mount(obj, remounted), '/media/usb')
        self.assertEqual(remounted, [True])
        device.Mount.assert_called_once()


class PartitionNotFormattedTests(unittest.TestCase):

    def test_subclasses_partition_not_mounted(self):
        self.assertTrue(issubclass(usb_mod.PartitionNotFormatted,
                                   usb_mod.PartitionNotMounted))

    def test_message_names_partition_and_action(self):
        err = usb_mod.PartitionNotFormatted('/dev/vdc1')
        self.assertIn('/dev/vdc1', str(err))
        self.assertIn('No usable filesystem', str(err))
        self.assertIn('FAT32', str(err))
        self.assertEqual(err.message, str(err))

    def test_details_propagates_partition_not_formatted(self):
        err = usb_mod.PartitionNotFormatted('/dev/vdc1')
        with patch('scripts.usb.platform.system', return_value='Linux'), \
                patch.object(usb_mod, 'details_udev', return_value=None), \
                patch.object(usb_mod, 'details_udisks2', side_effect=err):
            with self.assertRaises(usb_mod.PartitionNotFormatted):
                usb_mod.details('/dev/vdc1')

    def test_details_returns_none_when_no_filesystem_is_not_reported(self):
        # Sanity check: unrelated backend errors still yield None.
        with patch('scripts.usb.platform.system', return_value='Linux'), \
                patch.object(usb_mod, 'details_udev', return_value=None), \
                patch.object(usb_mod, 'details_udisks2',
                             side_effect=RuntimeError('dbus error')):
            self.assertIsNone(usb_mod.details('/dev/vdc1'))

    def test_cli_reports_message_and_exits_1(self):
        log = MagicMock()
        err = usb_mod.PartitionNotFormatted('/dev/vdc1')
        with patch.object(mbusb_cli.usb, 'is_block', return_value=True), \
                patch.object(mbusb_cli, 'details', side_effect=err), \
                patch.object(mbusb_cli, 'log', log):
            with self.assertRaises(SystemExit) as cm:
                mbusb_cli.cli_install_distro()
        self.assertEqual(cm.exception.code, 1)
        self.assertIn('No usable filesystem', str(log.call_args_list))


class DetailsUdevNoFilesystemTests(unittest.TestCase):
    """details_udev() reports unformatted partitions before trying to mount."""

    def test_partition_without_filesystem_raises_not_formatted(self):
        fake_dev = MagicMock()
        attrs = {'DEVTYPE': 'partition', 'ID_FS_TYPE': '',
                 'ID_FS_UUID': '', 'ID_FS_LABEL': ''}
        fake_dev.get.side_effect = lambda key: attrs.get(key)
        fake_pyudev = types.ModuleType('pyudev')
        fake_pyudev.Context = MagicMock()
        fake_pyudev.Device = MagicMock()
        fake_pyudev.Device.from_device_file = MagicMock(
            return_value=fake_dev)
        with patch.dict(sys.modules, {'pyudev': fake_pyudev}), \
                patch('scripts.usb.platform.system', return_value='Linux'), \
                patch('scripts.usb.subprocess.check_output',
                      return_value=b'/dev/vdc1 1 2 3 Linux\n'):
            with self.assertRaises(usb_mod.PartitionNotFormatted) as cm:
                usb_mod.details_udev('/dev/vdc1')
        self.assertIn('/dev/vdc1', str(cm.exception))


if __name__ == '__main__':
    unittest.main()