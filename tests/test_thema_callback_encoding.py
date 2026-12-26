import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from unittest.mock import MagicMock, patch


KNOOPPIX_ISO = 'knoppix_V8.6.1-2019-10-14-EN.iso'
KNOOPPIX_BASE = 'knoppix_V8.6.1-2019-10-14-EN'

# Latin-1 bytes as shipped in the Knoppix 8.6.1 LICENSE.txt that made
# update_distro_cfg_files() abort with UnicodeDecodeError (issue #498).
NON_UTF8_TEXT = b'Knoppix Lizenz f\xf6r Deutschland\n'


class ThemaCallbackEncodingTests(unittest.TestCase):
    """#498: update_distro_cfg_files must not trip on non-UTF-8 .txt files."""

    def run_pipeline(self, files):
        """Run update_distro_cfg_files on a fake Knoppix install tree.

        ``files`` maps a path relative to the extracted ISO directory to the
        raw bytes to write.  Returns (file bytes after the run, log mock).
        """
        from scripts import config, update_cfg_file
        with tempfile.TemporaryDirectory() as mount:
            install_dir = os.path.join(mount, 'multibootusb', KNOOPPIX_BASE)
            os.makedirs(install_dir)
            paths = {}
            for relpath, data in files.items():
                path = os.path.join(install_dir, *relpath.split('/'))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'wb') as f:
                    f.write(data)
                paths[relpath] = path
            efi_dir = os.path.join(mount, 'EFI', 'BOOT')
            os.makedirs(efi_dir)
            # Recognised by gen.grub_efi_exist() so no EFI binary is copied.
            with open(os.path.join(efi_dir, 'bootx64.efi'), 'wb') as f:
                f.write(b'multibootusb\x00')
            iso_link = os.path.join(mount, KNOOPPIX_ISO)
            saved = (config.usb_mount, config.image_path)
            config.usb_mount = mount
            config.image_path = iso_link
            log = MagicMock()
            try:
                usb_details = {'uuid': '1234-ABCD', 'label': 'MULTIBOOT',
                               'mount_point': mount, 'file_system': 'vfat'}
                with patch.object(update_cfg_file, 'details',
                                  MagicMock(return_value=usb_details)), \
                     patch.object(update_cfg_file, 'log', log), \
                     patch.object(update_cfg_file, 'update_mbusb_cfg_file'), \
                     patch.object(update_cfg_file.grub,
                                  'mbusb_update_grub_cfg'):
                    update_cfg_file.update_distro_cfg_files(
                        iso_link, 'L:', 'knoppix')
                result = {}
                for relpath, path in paths.items():
                    with open(path, 'rb') as f:
                        result[relpath] = f.read()
            finally:
                config.usb_mount, config.image_path = saved
        return result, log

    def logged(self, log):
        return '\n'.join(str(c) for c in log.call_args_list)

    def test_non_utf8_txt_is_skipped_and_logged(self):
        files = {
            'LICENSE.txt': NON_UTF8_TEXT,
            'README_Security.txt': b'ASCII only\n',
        }
        result, log = self.run_pipeline(files)
        self.assertEqual(result['LICENSE.txt'], NON_UTF8_TEXT)
        self.assertEqual(result['README_Security.txt'], b'ASCII only\n')
        self.assertIn('Unexpected encoding in', self.logged(log))
        self.assertIn('LICENSE.txt', self.logged(log))

    def test_valid_utf8_theme_desktop_image_is_rewritten(self):
        theme = ('title-text: ""\n'
                 'desktop-image: /boot/grub/themes/x.png\n'
                 'terminal-box: terminal_*.pf2\n')
        result, log = self.run_pipeline({'boot/grub/themes/theme.txt':
                                         theme.encode('utf-8')})
        expected = ('title-text: ""\n'
                    'desktop-image: "/multibootusb/%s/boot/grub/themes/x.png"\n'
                    'terminal-box: terminal_*.pf2' % KNOOPPIX_BASE)
        # The rewrite opens the file in text mode, so Windows writes CRLF.
        written = result['boot/grub/themes/theme.txt'].replace(
            b'\r\n', b'\n').decode('utf-8')
        self.assertEqual(written, expected)
        self.assertIn("Updating 'desktop-image: /boot/grub/themes/x.png'",
                      self.logged(log))

    def test_non_utf8_theme_is_not_rewritten(self):
        theme = (b'title-text: ""\n'
                 b'# f\xf6r\n'
                 b'desktop-image: /boot/grub/themes/x.png\n')
        result, log = self.run_pipeline({'boot/grub/themes/theme.txt': theme})
        self.assertEqual(result['boot/grub/themes/theme.txt'], theme)
        self.assertIn('Unexpected encoding in', self.logged(log))

    def test_utf8_txt_without_desktop_image_is_left_byte_identical(self):
        readme = b'# Hinweis f\xc3\xbcr Benutzer\n\n  trailing spaces  \n'
        result, log = self.run_pipeline({'README.txt': readme})
        self.assertEqual(result['README.txt'], readme)
        self.assertNotIn("Updating 'desktop-image", self.logged(log))


if __name__ == '__main__':
    unittest.main()