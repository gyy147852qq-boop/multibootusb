"""Tests for Artix Linux UEFI menu path rewriting (#408)."""
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import distro
from scripts import grub
from scripts.update_cfg_file import fix_abspath


ARTIX_ISO = 'artix-base-runit-20180406-x86_64'
ARTIX_ISO_SPACED = 'artix base'


def make_install(tmpdir, iso_base):
    install_dir = os.path.join(tmpdir, 'multibootusb', iso_base)
    os.makedirs(os.path.join(install_dir, 'boot', 'grub'))
    for name in ('vmlinuz-x86_64', 'intel-ucode.img', 'amd-ucode.img',
                 'initramfs-x86_64.img'):
        open(os.path.join(install_dir, 'boot', name), 'w').close()
    for name in ('grub.cfg', 'loopback.cfg', 'kernels.cfg', 'defaults.cfg',
                 'variable.cfg'):
        open(os.path.join(install_dir, 'boot', 'grub', name), 'w').close()
    return install_dir


class QuoteGrubExpandablePathTests(unittest.TestCase):

    def test_variable_path_without_spaces_stays_unquoted(self):
        path = '/multibootusb/' + ARTIX_ISO + '/boot/vmlinuz-$2'
        self.assertEqual(grub.quote_grub_expandable_path(path), path)

    def test_braced_variable_path_stays_unquoted(self):
        path = '/multibootusb/' + ARTIX_ISO + '/boot/initramfs-${kver}.img'
        self.assertEqual(grub.quote_grub_expandable_path(path), path)

    def test_spaces_use_double_quotes_and_keep_variable_expandable(self):
        path = '/multibootusb/' + ARTIX_ISO_SPACED + '/boot/vmlinuz-$2'
        self.assertEqual(grub.quote_grub_expandable_path(path),
                         '"/multibootusb/' + ARTIX_ISO_SPACED +
                         '/boot/vmlinuz-$2"')

    def test_backslashes_are_normalised_and_double_quotes_escaped(self):
        self.assertEqual(
            grub.quote_grub_expandable_path(
                'C:\\iso dir\\boot\\vmlinuz-$2'),
            '"C:/iso dir/boot/vmlinuz-$2"')
        self.assertEqual(
            grub.quote_grub_expandable_path('/a "b"/vmlinuz-$2'),
            '"/a \\"b\\"/vmlinuz-$2"')

    def test_none_and_empty_values_are_safe(self):
        self.assertEqual(grub.quote_grub_expandable_path(None), '')
        self.assertEqual(grub.quote_grub_expandable_path(''), '')


class ArtixAbspathRewriteTests(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory(prefix='mbusb-408-')
        self.install_dir = make_install(self.tmpdir.name, ARTIX_ISO)
        self.cfg = os.path.join(self.install_dir, 'boot', 'grub',
                                'kernels.cfg')

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_artix_kernel_variable_path_keeps_expansion(self):
        text = ('for kopt in x86_64 $kopts label=ARTIX_201804; do\n'
                '  menuentry "artix" "$title " {\n'
                '    linux /boot/vmlinuz-$2\n'
                '    initrd /boot/intel-ucode.img /boot/amd-ucode.img '
                '/boot/initramfs-x86_64.img\n'
                '  }\n'
                'done\n')
        out = fix_abspath(text, self.install_dir, ARTIX_ISO, self.cfg)
        prefix = '/multibootusb/' + ARTIX_ISO + '/'
        self.assertIn('linux ' + prefix + 'boot/vmlinuz-$2\n', out)
        self.assertNotIn("'" + prefix + 'boot/vmlinuz-$2', out)
        self.assertIn('initrd ' + prefix + 'boot/intel-ucode.img '
                      + prefix + 'boot/amd-ucode.img '
                      + prefix + 'boot/initramfs-x86_64.img\n', out)
        self.assertIn('label=ARTIX_201804', out)

    def test_braced_variable_and_source_line_are_rewritten(self):
        text = ('source /boot/grub/grub.cfg\n'
                'linux /boot/vmlinuz-${kver}.img\n')
        out = fix_abspath(text, self.install_dir, ARTIX_ISO, self.cfg)
        prefix = '/multibootusb/' + ARTIX_ISO + '/'
        self.assertIn('source ' + prefix + 'boot/grub/grub.cfg', out)
        self.assertIn('linux ' + prefix + 'boot/vmlinuz-${kver}.img', out)

    def test_artix_device_path_with_variable_is_left_alone(self):
        text = ('auto="img_dev=/dev/disk/by-uuid/${rootuuid} '
                'img_loop=${iso_path}"\n')
        out = fix_abspath(text, self.install_dir, ARTIX_ISO, self.cfg)
        self.assertEqual(out, text)

    def test_variable_path_with_iso_name_spaces_uses_double_quotes(self):
        install_dir = make_install(self.tmpdir.name, ARTIX_ISO_SPACED)
        cfg = os.path.join(install_dir, 'boot', 'grub', 'kernels.cfg')
        out = fix_abspath('linux /boot/vmlinuz-$2\n', install_dir,
                          ARTIX_ISO_SPACED, cfg)
        self.assertEqual(
            out, 'linux "/multibootusb/' + ARTIX_ISO_SPACED +
            '/boot/vmlinuz-$2"\n')

    def test_variable_path_prepends_boot_when_only_boot_dir_exists(self):
        text = 'linux /vmlinuz-$2\n'
        out = fix_abspath(text, self.install_dir, ARTIX_ISO, self.cfg)
        self.assertEqual(
            out, 'linux /multibootusb/' + ARTIX_ISO +
            '/boot/vmlinuz-$2\n')


class ArtixDetectionTests(unittest.TestCase):

    def detect(self, text):
        with tempfile.TemporaryDirectory() as cfg_dir:
            grub_dir = os.path.join(cfg_dir, 'boot', 'grub')
            os.makedirs(grub_dir)
            with open(os.path.join(grub_dir, 'kernels.cfg'), 'w',
                      encoding='utf-8') as f:
                f.write(text)
            with patch('scripts.iso.isolinux_bin_exist',
                       MagicMock(return_value=False)), \
                 patch('scripts._7zip.list_iso', MagicMock(return_value=[])):
                return distro.distro(cfg_dir, 'artix.iso')

    def test_artix_label_keyword_detected_as_arch(self):
        text = ('for kopt in x86_64 $kopts label=ARTIX_201804; do\n'
                '  linux /boot/vmlinuz-$2\n'
                'done\n')
        self.assertEqual(self.detect(text), 'arch')

    def test_artix_theme_keyword_detected_as_arch(self):
        text = 'grub_theme=/boot/grub/themes/artix/theme.txt\n'
        self.assertEqual(self.detect(text), 'arch')

    def test_unrelated_label_still_falls_back_to_memdisk(self):
        text = 'for kopt in x86_64 label=OTHER_201804; do done\n'
        self.assertEqual(self.detect(text), 'memdisk_iso')


if __name__ == '__main__':
    unittest.main()
