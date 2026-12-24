"""Tests for GRUB quoting of paths/titles containing spaces (#422)."""
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import grub
from scripts import menus
from scripts.update_cfg_file import fix_abspath


ISO_FILE = 'ubuntu-18.04_LTS amd64.iso'
ISO_BASE = 'ubuntu-18.04_LTS amd64'


class QuoteHelpersTests(unittest.TestCase):

    def test_plain_arguments_are_left_unquoted(self):
        self.assertEqual(grub.quote_grub_arg('debian-sid'), 'debian-sid')
        self.assertEqual(
            grub.quote_grub_path('/multibootusb/debian-sid/live/vmlinuz'),
            '/multibootusb/debian-sid/live/vmlinuz')

    def test_space_is_wrapped_in_single_quotes(self):
        self.assertEqual(
            grub.quote_grub_path('/multibootusb/' + ISO_BASE +
                                 '/boot/grub/grub.cfg'),
            "'/multibootusb/" + ISO_BASE + "/boot/grub/grub.cfg'")

    def test_embedded_single_quotes_are_escaped(self):
        self.assertEqual(grub.quote_grub_arg("it's"), "'it'\\''s'")
        self.assertEqual(
            grub.quote_grub_path("/multibootusb/it's/a b"),
            "'/multibootusb/it'\\''s/a b'")

    def test_backslashes_are_normalised_in_paths(self):
        self.assertEqual(
            grub.quote_grub_path('C:\\my iso\\boot\\grub.cfg'),
            "'C:/my iso/boot/grub.cfg'")
        self.assertEqual(grub.quote_grub_arg('a\\b'), "'a\\b'")

    def test_none_and_empty_values_are_safe(self):
        self.assertEqual(grub.quote_grub_arg(None), '')
        self.assertEqual(grub.quote_grub_arg(''), '')
        self.assertEqual(grub.quote_grub_path(None), '')
        self.assertEqual(grub.quote_grub_path(''), '')

    def test_multiple_paths_are_quoted_individually(self):
        self.assertEqual(
            grub.quote_grub_paths(
                ['/multibootusb/' + ISO_BASE + '/casper/a.img',
                 '/multibootusb/debian/live/b.img']),
            "'/multibootusb/" + ISO_BASE + "/casper/a.img'"
            " /multibootusb/debian/live/b.img")


class GrubCfgUpdateSpacesTests(unittest.TestCase):

    def setUp(self):
        self._old_usb_mount = config.usb_mount
        self._old_image_path = config.image_path
        self._old_distro = config.distro
        self.tmpdir = tempfile.mkdtemp(prefix='mbusb-422-')
        config.usb_mount = self.tmpdir
        config.image_path = os.path.join(self.tmpdir, ISO_FILE)
        config.distro = 'generic'
        self.install_dir = os.path.join(self.tmpdir, 'multibootusb', ISO_BASE)
        self.grub_cfg = os.path.join(self.tmpdir, 'multibootusb', 'grub',
                                     'grub.cfg')
        os.makedirs(os.path.dirname(self.grub_cfg), exist_ok=True)
        with open(self.grub_cfg, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# multibootusb grub.cfg\n')

    def tearDown(self):
        config.usb_mount = self._old_usb_mount
        config.image_path = self._old_image_path
        config.distro = self._old_distro
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _write(self, *parts, content=''):
        path = os.path.join(*parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(content)
        return path

    def _read_grub_cfg(self):
        with open(self.grub_cfg, 'r', encoding='utf-8') as f:
            return f.read()

    def test_distro_grub_cfg_configfile_path_is_quoted(self):
        self._write(self.install_dir, 'boot', 'grub', 'grub.cfg',
                    content='menuentry x {}\n')
        files = ['boot/grub/grub.cfg']
        with patch('scripts.iso.isolinux_bin_dir', return_value=False), \
             patch('scripts.iso.get_file_list',
                   side_effect=lambda link, pred:
                   [f for f in files if pred(f)]), \
             patch('scripts.iso.iso_size', return_value=1024 * 1024):
            grub.mbusb_update_grub_cfg()
        content = self._read_grub_cfg()
        self.assertIn(
            "     menuentry '" + ISO_BASE + "' {configfile "
            "'/multibootusb/" + ISO_BASE + "/boot/grub/grub.cfg'}\n",
            content)
        self.assertIn('#start ' + ISO_BASE + '\n', content)
        self.assertIn('#end ' + ISO_BASE + '\n', content)

    def test_grub2only_configfile_path_is_quoted(self):
        config.distro = 'grub2only'
        self._write(self.install_dir, 'boot', 'grub', 'grub.cfg',
                    content='menuentry x {}\n')
        files = ['boot/grub/grub.cfg']
        with patch('scripts.iso.isolinux_bin_dir', return_value=False), \
             patch('scripts.iso.get_file_list',
                   side_effect=lambda link, pred:
                   [f for f in files if pred(f)]), \
             patch('scripts.iso.iso_size', return_value=1024 * 1024):
            grub.mbusb_update_grub_cfg()
        self.assertIn(
            "     menuentry '" + ISO_BASE
            + "' {configfile /boot/grub/grub.cfg}\n",
            self._read_grub_cfg())

    def test_memtest_linux16_path_is_quoted(self):
        config.distro = 'memtest'
        with patch('scripts.iso.isolinux_bin_dir', return_value=False), \
             patch('scripts.iso.get_file_list', return_value=[]), \
             patch('scripts.iso.iso_size', return_value=1024), \
             patch('scripts.grub.iso2grub2',
                   side_effect=RuntimeError('forced failure')):
            grub.mbusb_update_grub_cfg()
        self.assertIn(
            "     menuentry '" + ISO_BASE + "' {linux16 "
            "'/multibootusb/" + ISO_BASE + "/BISOLINUX/MEMTEST'}\n",
            self._read_grub_cfg())

    def test_syslinux_configfile_path_is_quoted(self):
        self._write(self.install_dir, 'isolinux', 'syslinux.cfg',
                    content='label x\n')
        with patch('scripts.iso.isolinux_bin_dir', return_value='isolinux'), \
             patch('scripts.iso.get_file_list', return_value=[]), \
             patch('scripts.iso.iso_size', return_value=1024), \
             patch('scripts.grub.iso2grub2',
                   side_effect=RuntimeError('forced failure')):
            grub.mbusb_update_grub_cfg()
        self.assertIn(
            "     menuentry '" + ISO_BASE + "' {syslinux_configfile "
            "'/multibootusb/" + ISO_BASE + "/isolinux/syslinux.cfg'}\n",
            self._read_grub_cfg())

    def test_generated_loopback_cfg_is_quoted(self):
        self._write(self.install_dir, 'isolinux', 'isolinux.cfg',
                    content=('LABEL live\n'
                             'MENU LABEL Ubuntu Live\n'
                             'LINUX /casper/vmlinuz\n'
                             'INITRD /casper/initrd\n'
                             'APPEND boot=casper quiet\n'))
        self._write(self.install_dir, 'casper', 'vmlinuz', content='')
        self._write(self.install_dir, 'casper', 'initrd', content='')
        with patch('scripts.iso.isolinux_bin_dir', return_value='isolinux'), \
             patch('scripts.iso.get_file_list', return_value=[]), \
             patch('scripts.iso.iso_size', return_value=1024):
            grub.mbusb_update_grub_cfg()
        self.assertIn(
            "     menuentry '" + ISO_BASE + "' {configfile "
            "'/multibootusb/" + ISO_BASE + "/loopback.cfg'}\n",
            self._read_grub_cfg())
        with open(os.path.join(self.install_dir, 'loopback.cfg'),
                  'r', encoding='utf-8') as f:
            loopback = f.read()
        self.assertIn(
            "    linux '/multibootusb/" + ISO_BASE + "/casper/vmlinuz'"
            " boot=casper quiet\n", loopback)
        self.assertIn(
            "    initrd '/multibootusb/" + ISO_BASE + "/casper/initrd'\n",
            loopback)

    def test_raw_iso_entry_is_quoted(self):
        config.distro = 'raw_iso'
        with patch('scripts.iso.isolinux_bin_dir', return_value=False), \
             patch('scripts.iso.get_file_list', return_value=[]), \
             patch('scripts.iso.iso_size', return_value=1024), \
             patch('scripts.iso.iso_name', return_value=ISO_FILE):
            grub.mbusb_update_grub_cfg()
        content = self._read_grub_cfg()
        iso_path = "'/multibootusb/" + ISO_BASE + "/" + ISO_FILE + "'"
        self.assertIn("    search --set -f " + iso_path + "\n", content)
        self.assertIn("    menuentry '" + ISO_BASE + "' {\n", content)
        self.assertIn("    initrd16 " + iso_path + "\n", content)
        self.assertIn('#end ' + ISO_BASE + '\n', content)


class Iso2Grub2SpacesTests(unittest.TestCase):

    CFG = ('LABEL live\n'
           'MENU LABEL Ubuntu Live\n'
           'LINUX /casper/vmlinuz\n'
           'INITRD /casper/intel.img,/casper/amd.img\n'
           'APPEND boot=casper quiet\n')

    FILES = ('casper/vmlinuz', 'casper/intel.img', 'casper/amd.img')

    def _convert(self, iso_file, cfg_text, extra_files):
        iso_base = os.path.splitext(iso_file)[0]
        tmpdir = tempfile.mkdtemp(prefix='mbusb-422-')
        self.addCleanup(shutil.rmtree, tmpdir, True)
        old_mount, old_image = config.usb_mount, config.image_path
        config.usb_mount = tmpdir
        config.image_path = os.path.join(tmpdir, iso_file)
        try:
            install_dir = os.path.join(tmpdir, 'multibootusb', iso_base)
            isolinux_dir = os.path.join(install_dir, 'isolinux')
            os.makedirs(isolinux_dir)
            for rel in extra_files:
                path = os.path.join(install_dir, *rel.split('/'))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'wb'):
                    pass
            with open(os.path.join(isolinux_dir, 'isolinux.cfg'), 'w',
                      encoding='utf-8', newline='\n') as f:
                f.write(cfg_text)
            with patch('scripts.iso.isolinux_bin_dir',
                       return_value='isolinux'):
                out_path = grub.iso2grub2(install_dir, 'loopback.cfg')
            with open(out_path, 'r', encoding='utf-8') as f:
                return f.read()
        finally:
            config.usb_mount, config.image_path = old_mount, old_image

    def test_linux_and_multiple_initrd_paths_are_quoted(self):
        output = self._convert(ISO_FILE, self.CFG, self.FILES)
        self.assertIn(
            "    linux '/multibootusb/" + ISO_BASE + "/casper/vmlinuz'"
            " boot=casper quiet\n", output)
        self.assertIn(
            "    initrd '/multibootusb/" + ISO_BASE +
            "/casper/intel.img' '/multibootusb/" + ISO_BASE +
            "/casper/amd.img'\n", output)
        self.assertNotIn('linux /multibootusb', output)

    def test_plain_iso_name_keeps_paths_unquoted(self):
        output = self._convert('debian-12.iso', self.CFG, self.FILES)
        self.assertIn(
            '    linux /multibootusb/debian-12/casper/vmlinuz'
            ' boot=casper quiet\n', output)
        self.assertIn(
            '    initrd /multibootusb/debian-12/casper/intel.img'
            ' /multibootusb/debian-12/casper/amd.img\n', output)
        self.assertNotIn("'", output)

    def test_append_initrd_paths_are_quoted(self):
        cfg = ('LABEL live\n'
               'MENU LABEL Ubuntu Live\n'
               'KERNEL /casper/vmlinuz\n'
               'APPEND initrd=/casper/intel.img,/casper/amd.img quiet\n')
        output = self._convert(ISO_FILE, cfg, self.FILES)
        self.assertIn(
            "    linux '/multibootusb/" + ISO_BASE + "/casper/vmlinuz'"
            " quiet\n", output)
        self.assertIn(
            "    initrd '/multibootusb/" + ISO_BASE +
            "/casper/intel.img' '/multibootusb/" + ISO_BASE +
            "/casper/amd.img'\n", output)


class FixAbspathGrubQuotingTests(unittest.TestCase):

    def test_grub_config_rewrite_is_quoted_for_iso_name_with_spaces(self):
        content = ('menuentry "Ubuntu" {\n'
                   '\tlinux\t/casper/vmlinuz quiet splash ---\n'
                   '\tinitrd\t/casper/initrd\n'
                   '}\n')
        with patch('os.path.exists', MagicMock(return_value=False)), \
             patch('scripts.update_cfg_file.log', MagicMock()):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_BASE,
                              ISO_BASE, 'boot/grub/loopback.cfg')
        self.assertIn(
            "\tlinux\t'/multibootusb/" + ISO_BASE +
            "/casper/vmlinuz' quiet splash ---\n", out)
        self.assertIn(
            "\tinitrd\t'/multibootusb/" + ISO_BASE + "/casper/initrd'\n",
            out)

    def test_grub_config_rewrite_exception_is_quoted(self):
        def exists(path):
            return path.replace('\\', '/').endswith('/casper/vmlinuz')
        content = 'linux /casper/vmlinuz.efi quiet\n'
        with patch('os.path.exists', side_effect=exists), \
             patch('scripts.update_cfg_file.log', MagicMock()):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_BASE,
                              ISO_BASE, 'boot/grub/grub.cfg')
        self.assertEqual(
            out, "linux '/multibootusb/" + ISO_BASE + "/casper/vmlinuz' quiet\n")

    def test_syslinux_config_is_not_grub_quoted(self):
        content = 'append initrd=/casper/initrd quiet\n'
        with patch('os.path.exists', MagicMock(return_value=False)), \
             patch('scripts.update_cfg_file.log', MagicMock()):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_BASE,
                              ISO_BASE, 'isolinux/isolinux.cfg')
        self.assertIn('/multibootusb/' + ISO_BASE + '/casper/initrd', out)
        self.assertNotIn("'", out)

    def test_grub_in_iso_directory_name_does_not_quote_syslinux(self):
        iso_base = 'super_grub2_disk_x amd64'
        install_dir = '/usb/multibootusb/' + iso_base
        content = 'append initrd=/casper/initrd quiet\n'
        with patch('os.path.exists', MagicMock(return_value=False)), \
             patch('scripts.update_cfg_file.log', MagicMock()):
            out = fix_abspath(content, install_dir, iso_base,
                              install_dir + '/isolinux/isolinux.cfg')
        self.assertNotIn("'", out)
        self.assertIn('/multibootusb/' + iso_base + '/casper/initrd', out)


class MenusGrubQuotingTests(unittest.TestCase):

    def setUp(self):
        self._old_image_path = config.image_path

    def tearDown(self):
        config.image_path = self._old_image_path

    def test_memdisk_iso_grub_entry_quotes_title_and_paths(self):
        config.image_path = '/isos/' + ISO_FILE
        with patch('scripts.iso.iso_name', return_value=ISO_FILE), \
             patch('scripts.menus.MemoryCheck') as mem:
            mem.return_value.value = 3072
            out = menus.memdisk_iso_cfg(syslinux=False, grub=True)
        iso_path = "'/multibootusb/" + ISO_BASE + "/" + ISO_FILE + "'"
        self.assertIn('    search --set -f ' + iso_path + '\n', out)
        self.assertIn("    menuentry '" + ISO_BASE + "' {\n", out)
        self.assertIn('    initrd16 ' + iso_path + '\n', out)

    def test_memdisk_img_grub_entry_plain_name_stays_unquoted(self):
        config.image_path = '/isos/debian-12.iso'
        with patch('scripts.iso.iso_name', return_value='debian-12.iso'), \
             patch('scripts.menus.MemoryCheck') as mem:
            mem.return_value.value = 3072
            out = menus.memdisk_img_cfg(syslinux=False, grub=True)
        self.assertIn(
            '    search --set -f /multibootusb/debian-12/debian-12.iso\n',
            out)
        self.assertIn('    menuentry debian-12 {\n', out)
        self.assertNotIn("'", out)

    def test_pc_tool_grub_title_with_spaces_is_quoted(self):
        config.image_path = '/isos/' + ISO_FILE
        out = menus.pc_tool_config(syslinux=False, grub=True)
        self.assertTrue(out.startswith("menuentry '" + ISO_BASE + "' {\n"))


if __name__ == '__main__':
    unittest.main()