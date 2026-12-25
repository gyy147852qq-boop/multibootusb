import os
import tempfile
import unittest
from unittest.mock import patch

from scripts import config
from scripts import install
from scripts import syslinux


DISTRO_MODULES = {
    'ldlinux.c32': b'distro-6.04-ldlinux',
    'libcom32.c32': b'distro-6.04-libcom32',
    'vesamenu.c32': b'distro-6.04-vesamenu',
}
BUNDLED_MODULES = {
    'ldlinux.c32': b'bundled-6.03-ldlinux',
    'libcom32.c32': b'bundled-6.03-libcom32',
    'vesamenu.c32': b'bundled-6.03-vesamenu',
}
CUSTOM_MODULE = b'distro-custom'


class SyslinuxModuleSyncTests(unittest.TestCase):
    """#474: distro .c32 modules must match the bundled syslinux version."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = tmp.name
        self.usb_mount = os.path.join(root, 'usb')
        self.iso_dir = os.path.join(self.usb_mount, 'multibootusb',
                                    'fake', 'isolinux')
        self.iso_cfg_dir = os.path.join(root, 'iso_cfg_ext_dir')
        self.host_dir = os.path.join(root, 'host')
        self.bundled_dir = os.path.join(
            self.host_dir, 'syslinux', 'modules', '6')
        os.makedirs(self.iso_dir)
        os.makedirs(self.iso_cfg_dir)
        os.makedirs(self.bundled_dir)
        for name, content in DISTRO_MODULES.items():
            self._write(os.path.join(self.iso_dir, name), content)
        self._write(os.path.join(self.iso_dir, 'custom.c32'), CUSTOM_MODULE)
        for name, content in BUNDLED_MODULES.items():
            self._write(os.path.join(self.bundled_dir, name), content)

    @staticmethod
    def _write(path, content):
        with open(path, 'wb') as f:
            f.write(content)

    @staticmethod
    def _read(path):
        with open(path, 'rb') as f:
            return f.read()

    def _run_syslinux_distro_dir(self, returncode, version='6'):
        with patch.object(config, 'usb_disk', '/dev/sdb1'), \
                patch.object(config, 'syslinux_version', ''), \
                patch.object(config, 'status_text', ''), \
                patch.object(syslinux, '_usb_details',
                             return_value={'file_system': 'FAT32',
                                           'mount_point': self.usb_mount}), \
                patch.object(syslinux, 'isolinux_bin_exist',
                             return_value=True), \
                patch.object(syslinux, 'isolinux_bin_dir',
                             return_value='/isolinux'), \
                patch.object(syslinux, 'isolinux_bin_path',
                             return_value='isolinux/isolinux.bin'), \
                patch.object(syslinux, 'iso_cfg_ext_dir',
                             return_value=self.iso_cfg_dir), \
                patch.object(syslinux, 'isolinux_version',
                             return_value=version), \
                patch.object(syslinux.platform, 'system',
                             return_value='Windows'), \
                patch.object(syslinux, 'resource_path',
                             side_effect=lambda path: path), \
                patch.object(syslinux, 'multibootusb_host_dir',
                             return_value=self.host_dir), \
                patch.object(install, 'multibootusb_host_dir',
                             return_value=self.host_dir), \
                patch.object(syslinux.subprocess, 'call',
                             return_value=returncode) as call:
            result = syslinux.syslinux_distro_dir(
                '/dev/sdb1', 'fake.iso', 'debian')
        return result, call

    def test_successful_install_replaces_c32_modules_with_bundled(self):
        self._run_syslinux_distro_dir(0)
        for name, content in BUNDLED_MODULES.items():
            self.assertEqual(self._read(os.path.join(self.iso_dir, name)),
                             content, name)
        self.assertEqual(self._read(os.path.join(self.iso_dir, 'custom.c32')),
                         CUSTOM_MODULE)

    def test_failed_install_keeps_distro_modules(self):
        self._run_syslinux_distro_dir(1)
        for name, content in DISTRO_MODULES.items():
            self.assertEqual(self._read(os.path.join(self.iso_dir, name)),
                             content, name)
        self.assertEqual(self._read(os.path.join(self.iso_dir, 'custom.c32')),
                         CUSTOM_MODULE)

    def test_unknown_version_returns_false_without_replacing(self):
        result, call = self._run_syslinux_distro_dir(0, version=None)
        self.assertIs(result, False)
        call.assert_not_called()
        self.assertEqual(
            self._read(os.path.join(self.iso_dir, 'ldlinux.c32')),
            DISTRO_MODULES['ldlinux.c32'])


if __name__ == '__main__':
    unittest.main()