"""Regression tests for probing non-UTF-8 files in iso2grub2() (#350).

Debian 9 ISOs contain text files such as constitution.txt that are not valid
UTF-8.  The old converter choked on them with UnicodeDecodeError while
"Probing" files; iso2grub2() must only read syslinux *.cfg files and tolerate
invalid bytes in them.
"""
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import grub


ISO_NAME = 'debian-9.4.0-amd64-DVD-1.iso'
ISO_BASE = 'debian-9.4.0-amd64-DVD-1'
ISOLINUX_DIR = 'isolinux'


class Iso2Grub2NonUtf8ProbeTests(unittest.TestCase):
    def setUp(self):
        self._old_usb_mount = config.usb_mount
        self._old_image_path = config.image_path
        self.tmpdir = tempfile.mkdtemp(prefix='mbusb-350-')
        config.usb_mount = self.tmpdir
        config.image_path = os.path.join(self.tmpdir, ISO_NAME)
        self.install_dir = os.path.join(self.tmpdir, 'multibootusb', ISO_BASE)
        os.makedirs(os.path.join(self.install_dir, 'isolinux'))

    def tearDown(self):
        config.usb_mount = self._old_usb_mount
        config.image_path = self._old_image_path
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _write_bytes(self, relpath, data):
        path = os.path.join(self.install_dir, *relpath.split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)

    def _run_iso2grub2(self):
        with patch('scripts.iso.isolinux_bin_dir', return_value=ISOLINUX_DIR):
            return grub.iso2grub2(self.install_dir, 'loopback.cfg')

    def test_non_utf8_text_files_are_not_probed(self):
        # Files like README.mirrors.txt / constitution.txt carry Latin-1 or
        # other non-UTF-8 bytes; they must not be read as syslinux configs.
        self._write_bytes('isolinux/isolinux.cfg',
                          b'LABEL live\n'
                          b'MENU LABEL Debian Live\n'
                          b'KERNEL /install.amd/vmlinuz\n'
                          b'INITRD /install.amd/initrd.gz\n'
                          b'APPEND boot=live ---\n')
        self._write_bytes('README.mirrors.txt', b'caf\xe9 mirror\n')
        self._write_bytes('md5sum.txt', b'deadbeef  constitution.txt\n')
        self._write_bytes('constitution.txt', b'"We the people" \xff\xfe\n')
        self._write_bytes('install.amd/xen/debian.cfg',
                          b'# cfgs outside isolinux may also contain \xe9\n')

        out_path = self._run_iso2grub2()

        self.assertTrue(out_path)
        with open(out_path, 'r', encoding='utf-8') as f:
            output = f.read()
        self.assertIn('menuentry "Debian Live" {', output)
        self.assertIn('    linux /install.amd/vmlinuz boot=live ---\n', output)

    def test_non_utf8_cfg_is_decoded_with_errors_ignored(self):
        self._write_bytes('isolinux/isolinux.cfg',
                          b'LABEL live\n'
                          b'MENU LABEL Debian Live caf\xe9\n'
                          b'KERNEL /install.amd/vmlinuz\n'
                          b'APPEND boot=live \xe9\xff\n')

        out_path = self._run_iso2grub2()

        self.assertTrue(out_path)
        with open(out_path, 'r', encoding='utf-8') as f:
            output = f.read()
        self.assertIn('menuentry "Debian Live caf', output)
        self.assertIn('    linux /install.amd/vmlinuz boot=live \n', output)


if __name__ == '__main__':
    unittest.main()