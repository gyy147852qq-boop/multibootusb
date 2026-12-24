import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from unittest.mock import MagicMock, patch

from scripts.update_cfg_file import (ConfigTweakerParam, UbuntuConfigTweaker,
                                     fix_abspath)


ISO_NAME = 'ubuntu-24.04-desktop-amd64.iso'


def tune(content, persistence_size=0):
    params = ConfigTweakerParam(
        '/isos/' + ISO_NAME, '/multibootusb/' + ISO_NAME, persistence_size,
        '1234-ABCD', 'L:', 'L:', 'vfat')
    return UbuntuConfigTweaker('ubuntu', params).tweak(content)


class UbuntuConfigTweakerTests(unittest.TestCase):

    def test_modern_casper_entry_is_tweaked(self):
        content = ('menuentry "Try or Install Ubuntu" {\n'
                   '\tset gfxpayload=keep\n'
                   '\tlinux\t/casper/vmlinuz file=/cdrom/preseed/ubuntu.seed'
                   ' maybe-ubiquity quiet splash ---\n'
                   '\tinitrd\t/casper/initrd\n'
                   '}\n')
        out = tune(content)
        for token in ['ignore_bootid',
                      'live-media-path=/multibootusb/%s/casper' % ISO_NAME,
                      'cdrom-detect/try-usb=true',
                      'floppy.allowed_drive_mask=0',
                      'ignore_uuid',
                      'root=UUID=1234-ABCD']:
            self.assertIn(token, out)
        kernel_line = [l for l in out.splitlines() if 'vmlinuz' in l][0]
        self.assertTrue(kernel_line.endswith(' ---'))

    def test_legacy_boot_casper_entry_still_tweaked(self):
        content = ('label live\n'
                   '\tappend initrd=/casper/initrd boot=casper quiet --\n')
        out = tune(content)
        self.assertIn('ignore_bootid', out)
        self.assertIn('live-media-path=/multibootusb/%s/casper' % ISO_NAME, out)

    def test_persistence_params_added_for_modern_entry(self):
        content = ('menuentry "Try or Install Ubuntu" {\n'
                   '\tlinux\t/casper/vmlinuz quiet splash ---\n'
                   '}\n')
        out = tune(content, persistence_size=1024 * 1024 * 1024)
        self.assertIn(' persistent', out)
        self.assertIn('persistent-path=/multibootusb/' + ISO_NAME, out)

    def test_modern_entry_tweaked_after_abspath_rewrite(self):
        content = ('menuentry "Try or Install Ubuntu" {\n'
                   '\tlinux\t/casper/vmlinuz quiet splash ---\n'
                   '\tinitrd\t/casper/initrd\n'
                   '}\n')
        with patch('os.path.exists', MagicMock(return_value=False)), \
             patch('scripts.update_cfg_file.log', MagicMock()):
            rewritten = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                                    ISO_NAME, 'boot/grub/grub.cfg')
        self.assertIn('/multibootusb/%s/casper/vmlinuz' % ISO_NAME, rewritten)
        out = tune(rewritten)
        self.assertIn('ignore_bootid', out)
        self.assertIn('live-media-path=/multibootusb/%s/casper' % ISO_NAME, out)

    def test_unrelated_entry_is_untouched(self):
        content = 'label memtest\n\tlinux /boot/memtest86+.bin\n'
        self.assertEqual(tune(content), content)


if __name__ == '__main__':
    unittest.main()
