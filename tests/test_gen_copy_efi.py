import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import gen


class CopyMultibootUsbDirEfiTests(unittest.TestCase):
    """copy_mbusb_dir_usb() must not wipe an existing EFI directory on the USB."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.usb = os.path.join(self.tmp.name, "usb")
        os.makedirs(self.usb)
        self.resource_root = os.path.join(self.tmp.name, "resources")
        self._build_resource_tree()

    def _build_resource_tree(self, include_efi=True):
        os.makedirs(os.path.join(self.resource_root, "data", "multibootusb", "grub", "x86_64-efi"),
                    exist_ok=True)
        efi_root = os.path.join(self.resource_root, "data", "EFI")
        if not include_efi:
            shutil.rmtree(efi_root, ignore_errors=True)
        menus_zip = os.path.join(self.resource_root, "data", "multibootusb", "grub", "menus.zip")
        with zipfile.ZipFile(menus_zip, "w") as zf:
            zf.writestr("grub.cfg", "menuentry test {}\n")
        if include_efi:
            efi_boot = os.path.join(self.resource_root, "data", "EFI", "BOOT")
            os.makedirs(efi_boot)
            with open(os.path.join(efi_boot, "multibootusb_grub2.txt"), "w") as fh:
                fh.write("grub2 marker\n")
            with open(os.path.join(efi_boot, "bootx64.efi"), "wb") as fh:
                fh.write(b"MZ-efi")

    def _resource_path(self, relative_path):
        return os.path.join(self.resource_root, relative_path)

    def _make_windows_efi(self):
        win_dir = os.path.join(self.usb, "EFI", "Microsoft", "Boot")
        os.makedirs(win_dir)
        bootmgfw = os.path.join(win_dir, "bootmgfw.efi")
        with open(bootmgfw, "wb") as fh:
            fh.write(b"MZ-windows-boot")
        return bootmgfw

    def _run_copy(self):
        with patch("scripts.usb.details",
                   return_value={"mount_point": self.usb}), \
             patch.object(gen, "resource_path", side_effect=self._resource_path):
            return gen.copy_mbusb_dir_usb("/dev/sdb1")

    def test_existing_windows_efi_files_are_preserved(self):
        bootmgfw = self._make_windows_efi()

        result = self._run_copy()

        self.assertTrue(result)
        self.assertTrue(os.path.exists(bootmgfw))
        with open(bootmgfw, "rb") as fh:
            self.assertEqual(fh.read(), b"MZ-windows-boot")
        marker = os.path.join(self.usb, "EFI", "BOOT", "multibootusb_grub2.txt")
        self.assertTrue(os.path.exists(marker))
        self.assertTrue(os.path.exists(
            os.path.join(self.usb, "EFI", "BOOT", "bootx64.efi")))

    def test_efi_directory_is_created_when_missing(self):
        result = self._run_copy()

        self.assertTrue(result)
        self.assertTrue(os.path.exists(
            os.path.join(self.usb, "EFI", "BOOT", "multibootusb_grub2.txt")))

    def test_existing_efi_survives_missing_resource_efi(self):
        bootmgfw = self._make_windows_efi()
        self._build_resource_tree(include_efi=False)

        result = self._run_copy()

        self.assertTrue(os.path.exists(bootmgfw))
        self.assertTrue(os.path.exists(
            os.path.join(self.usb, "multibootusb", "grub", "x86_64-efi")))
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()