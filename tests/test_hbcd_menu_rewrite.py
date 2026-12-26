import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import config
from scripts import update_cfg_file


class HbcdMenuRewriteTests(unittest.TestCase):
    """HBCD installation must rewrite menu.lst contents, not replace it with a path."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.usb = os.path.join(self.tmp.name, "usb")
        self.mbusb_dir = os.path.join(self.usb, "multibootusb")
        os.makedirs(self.mbusb_dir)
        self.iso_path = os.path.join(self.tmp.name, "hbcd-test.iso")
        with open(self.iso_path, "wb") as fh:
            fh.write(b"fake iso")
        self.sys_cfg = os.path.join(self.mbusb_dir, "syslinux.cfg")
        with open(self.sys_cfg, "w", encoding="utf-8") as fh:
            fh.write("DEFAULT menu.c32\n")
        self.menu_lst = os.path.join(self.mbusb_dir, "menu.lst")
        self.original_menu = (
            "timeout 30\n"
            "title Hiren's BootCD\n"
            "kernel /HBCD/menu.lst\n"
            "initrd /HBCD/initrd.gz\n"
        )
        with open(self.menu_lst, "w", encoding="utf-8") as fh:
            fh.write(self.original_menu)

    def _run_update(self):
        with patch.multiple(config, image_path=self.iso_path), \
             patch.object(update_cfg_file, "isolinux_bin_exist", return_value=True), \
             patch.object(update_cfg_file, "isolinux_bin_dir", return_value="isolinux"):
            update_cfg_file.update_mbusb_cfg_file(
                self.iso_path, "uuid-1234", self.usb, "hbcd")

    def test_menu_lst_contents_are_rewritten_in_place(self):
        self._run_update()

        with open(self.menu_lst, "r", encoding="utf-8") as fh:
            rewritten = fh.read()
        self.assertEqual(
            rewritten,
            "timeout 30\n"
            "title Hiren's BootCD\n"
            "kernel /multibootusb/hbcd-test/HBCD/menu.lst\n"
            "initrd /multibootusb/hbcd-test/HBCD/initrd.gz\n")

    def test_syslinux_cfg_gets_hbcd_entry(self):
        self._run_update()

        with open(self.sys_cfg, "r", encoding="utf-8") as fh:
            cfg = fh.read()
        self.assertIn("#start hbcd-test", cfg)
        self.assertIn("BOOT /multibootusb/hbcd-test/isolinux/hbcd.bs", cfg)
        self.assertIn("#end hbcd-test", cfg)


if __name__ == "__main__":
    unittest.main()