import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import install


def write_file(path, data=b'MZ-bootx64'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(data)
    return path


def find_ci(root, *parts):
    cur = root
    for part in parts:
        try:
            names = os.listdir(cur)
        except OSError:
            return None
        for name in names:
            if name.lower() == part.lower():
                cur = os.path.join(cur, name)
                break
        else:
            return None
    return cur


class EnsureWindowsBootmgfwTests(unittest.TestCase):
    """#353: copy EFI/BOOT/bootx64.efi to EFI/Microsoft/Boot/bootmgfw.efi."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.mount = self.tmp.name

    def test_copies_bootx64_to_missing_bootmgfw(self):
        src = write_file(os.path.join(self.mount, 'efi', 'boot', 'bootx64.efi'))
        log = MagicMock()
        with patch.object(install, 'log', log):
            self.assertTrue(install.ensure_windows_bootmgfw(self.mount))
        dest = find_ci(self.mount, 'EFI', 'Microsoft', 'Boot', 'bootmgfw.efi')
        self.assertIsNotNone(dest)
        with open(src, 'rb') as a, open(dest, 'rb') as b:
            self.assertEqual(a.read(), b.read())
        self.assertTrue(any('Copied' in str(c) for c in log.call_args_list))

    def test_uppercase_efi_dirs(self):
        write_file(os.path.join(self.mount, 'EFI', 'BOOT', 'bootx64.efi'))
        with patch.object(install, 'log'):
            self.assertTrue(install.ensure_windows_bootmgfw(self.mount))
        dest = find_ci(self.mount, 'EFI', 'Microsoft', 'Boot', 'bootmgfw.efi')
        self.assertIsNotNone(dest)
        self.assertTrue(os.path.isfile(dest))

    def test_existing_bootmgfw_is_kept(self):
        write_file(os.path.join(self.mount, 'efi', 'boot', 'bootx64.efi'))
        existing = write_file(
            os.path.join(self.mount, 'EFI', 'Microsoft', 'Boot', 'bootmgfw.efi'),
            b'original-windows-loader')
        with patch.object(install, 'log'):
            self.assertTrue(install.ensure_windows_bootmgfw(self.mount))
        with open(existing, 'rb') as fh:
            self.assertEqual(fh.read(), b'original-windows-loader')

    def test_missing_bootx64_returns_false_and_logs(self):
        os.makedirs(os.path.join(self.mount, 'efi', 'boot'))
        log = MagicMock()
        with patch.object(install, 'log', log):
            self.assertFalse(install.ensure_windows_bootmgfw(self.mount))
        self.assertIsNone(find_ci(self.mount, 'EFI', 'Microsoft', 'Boot',
                                  'bootmgfw.efi'))
        self.assertTrue(any('bootx64.efi' in str(c)
                            for c in log.call_args_list))

    def test_no_efi_dir_returns_false_and_logs(self):
        log = MagicMock()
        with patch.object(install, 'log', log):
            self.assertFalse(install.ensure_windows_bootmgfw(self.mount))
        self.assertEqual(os.listdir(self.mount), [])
        self.assertTrue(any('no EFI directory' in str(c)
                            for c in log.call_args_list))

    def test_ci_child_returns_existing_casing(self):
        os.makedirs(os.path.join(self.mount, 'Efi', 'BOOT'))
        self.assertEqual(install._ci_child(self.mount, 'EFI'),
                         os.path.join(self.mount, 'Efi'))
        self.assertEqual(
            install._ci_child(os.path.join(self.mount, 'Efi'), 'boot'),
            os.path.join(self.mount, 'Efi', 'BOOT'))


class InstallDistroWindowsWiringTests(unittest.TestCase):
    """install_distro() must call ensure_windows_bootmgfw for Windows only."""

    def _run(self, distro, ensure):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        mount = tmp.name
        os.makedirs(os.path.join(mount, 'multibootusb'))
        image = os.path.join(mount, 'win.iso')
        with open(image, 'wb') as fh:
            fh.write(b'iso')
        with patch.object(config, 'usb_mount', mount), \
                patch.object(config, 'image_path', image), \
                patch.object(config, 'distro', distro), \
                patch.object(config, 'persistence', 0), \
                patch.object(install.iso, 'iso_file_list', return_value=[]), \
                patch.object(install, 'iso_extract_full') as extract, \
                patch.object(install, 'ensure_windows_bootmgfw', ensure), \
                patch.object(install, 'install_patch'):
            install.install_distro()
        return extract, ensure

    def test_windows_extract_triggers_bootmgfw_copy(self):
        ensure = MagicMock(return_value=True)
        extract, ensure = self._run('Windows', ensure)
        extract.assert_called_once()
        ensure.assert_called_once()

    def test_other_distros_do_not_trigger_bootmgfw_copy(self):
        ensure = MagicMock()
        extract, ensure = self._run('pc-unlocker', ensure)
        extract.assert_called_once()
        ensure.assert_not_called()


if __name__ == '__main__':
    unittest.main()