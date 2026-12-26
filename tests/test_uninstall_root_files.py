import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import config
from scripts import uninstall_distro


class UninstallRootFileSafetyTests(unittest.TestCase):
    """Uninstalling a distro stored below /multibootusb/<iso> must not delete USB-root files."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.usb = self.tmp.name
        self.fake_efi_resource = self._write(
            "_resource/EFI/BOOT/bootx64.efi", "RESTORED-EFI-BOOTX64")

    def _write(self, relative_path, content):
        path = os.path.join(self.usb, relative_path)
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path

    def _read(self, relative_path):
        with open(os.path.join(self.usb, relative_path), encoding="utf-8") as fh:
            return fh.read()

    def _run_uninstall(self, target_distro, dir_name):
        def fake_resource(relative_path):
            self.assertEqual(
                relative_path,
                os.path.join("data", "EFI", "BOOT", "bootx64.efi"))
            return self.fake_efi_resource

        with patch.object(uninstall_distro, "details",
                          return_value={"mount_point": self.usb}), \
             patch.object(uninstall_distro, "update_sys_cfg_file"), \
             patch.object(uninstall_distro, "update_grub_cfg_file"), \
             patch.object(uninstall_distro.gen, "grub_efi_exist", return_value=True), \
             patch.object(uninstall_distro.gen, "resource_path",
                          side_effect=fake_resource), \
             patch.object(uninstall_distro.subprocess, "call", return_value=0), \
             patch.multiple(config, usb_disk="E:", usb_mount=self.usb):
            uninstall_distro.do_uninstall_distro(target_distro, dir_name)

    def test_ubuntu_uninstall_keeps_shared_efi_boot_and_windows_files(self):
        name = "ubuntu-16.04.4-desktop-amd64"
        self._write("EFI/BOOT/bootx64.efi", "MBUSB-EFI")
        self._write("EFI/BOOT/multibootusb_grub2.txt", "marker")
        self._write("EFI/Microsoft/Boot/bootmgfw.efi", "WINDOWS-UEFI")
        self._write("boot/BCD", "WINDOWS-BOOT")
        self._write("sources/boot.wim", "WINDOWS-WIM")
        self._write("multibootusb/%s/multibootusb.cfg" % name, "ubuntu")
        self._write("multibootusb/%s/iso_file_list.cfg" % name,
                    "EFI\nEFI/BOOT\nEFI/BOOT/bootx64.efi\nboot\nboot/BCD\n"
                    "casper\ncasper/vmlinuz\n")
        self._write("multibootusb/ubuntu-14.04.5-desktop-amd64/keep.txt", "other")

        # The CLI passes the install directory name as target_distro, so the
        # real distro type must come from multibootusb.cfg.
        self._run_uninstall(name, name)

        self.assertFalse(os.path.exists(
            os.path.join(self.usb, "multibootusb", name)))
        self.assertEqual(self._read("EFI/BOOT/bootx64.efi"), "MBUSB-EFI")
        self.assertTrue(os.path.exists(
            os.path.join(self.usb, "EFI", "BOOT", "multibootusb_grub2.txt")))
        self.assertTrue(os.path.exists(
            os.path.join(self.usb, "EFI", "Microsoft", "Boot", "bootmgfw.efi")))
        self.assertTrue(os.path.exists(
            os.path.join(self.usb, "boot", "BCD")))
        self.assertTrue(os.path.exists(
            os.path.join(self.usb, "sources", "boot.wim")))
        self.assertTrue(os.path.exists(os.path.join(
            self.usb, "multibootusb", "ubuntu-14.04.5-desktop-amd64", "keep.txt")))

    def test_generic_uninstall_still_removes_its_usb_root_files(self):
        name = "demo-generic"
        self._write("casper/vmlinuz", "root-casper")
        self._write("boot/BCD", "root-boot")
        self._write("EFI/BOOT/bootx64.efi", "ROOT-EFI")
        self._write("multibootusb/%s/multibootusb.cfg" % name, "generic")
        self._write("multibootusb/%s/iso_file_list.cfg" % name,
                    "casper\ncasper/vmlinuz\nboot\nboot/BCD\nEFI\n")

        self._run_uninstall(name, name)

        self.assertFalse(os.path.exists(os.path.join(self.usb, "casper")))
        self.assertFalse(os.path.exists(os.path.join(self.usb, "boot")))
        self.assertEqual(self._read("EFI/BOOT/bootx64.efi"), "RESTORED-EFI-BOOTX64")

    def test_windows_uninstall_still_removes_its_usb_root_files(self):
        name = "win10-enterprise"
        self._write("bootmgr", "BOOTMGR")
        self._write("sources/boot.wim", "WIM")
        self._write("EFI/Microsoft/Boot/bootmgfw.efi", "MS-EFI")
        self._write("multibootusb/%s/multibootusb.cfg" % name, "Windows")
        self._write("multibootusb/%s/iso_file_list.cfg" % name,
                    "bootmgr\nsources\nsources/boot.wim\nEFI\n")

        self._run_uninstall(name, name)

        self.assertFalse(os.path.exists(os.path.join(self.usb, "bootmgr")))
        self.assertFalse(os.path.exists(os.path.join(self.usb, "sources")))
        self.assertEqual(self._read("EFI/BOOT/bootx64.efi"), "RESTORED-EFI-BOOTX64")


class DistroExtractsToUsbRootTests(unittest.TestCase):

    def test_full_root_extraction_distros_are_recognised(self):
        for distro in ("Windows", "generic", "ReactOS", "pc-unlocker",
                       "pc-tool", "grub2only", "grub4dos", " GRUB4DOS "):
            self.assertTrue(
                uninstall_distro.distro_extracts_to_usb_root(distro), distro)

    def test_directory_installed_and_specially_handled_distros_are_not_root(self):
        for distro in ("ubuntu", "fedora", "opensuse", "ipfire",
                       "trinity-rescue", "wifislax", "avira-rs", "alpine",
                       "", None):
            self.assertFalse(
                uninstall_distro.distro_extracts_to_usb_root(distro), distro)


if __name__ == "__main__":
    unittest.main()