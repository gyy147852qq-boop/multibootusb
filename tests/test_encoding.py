import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import imager
from scripts import uninstall_distro


class ImagerDecodingTests(unittest.TestCase):
    """#461: non-UTF-8 strings from lsblk must not crash detection."""

    def test_usb_detail_tolerates_non_utf8_model(self):
        outputs = [b"sdb 1 1 1000 0 disk\n", b"USB F\xf6\xf6 Flash\n"]
        with patch("platform.system", return_value="Linux"), \
             patch("subprocess.check_output", side_effect=outputs):
            info = imager.Imager.imager_usb_detail("/dev/sdb")
        self.assertEqual(info.total_size, b"1000")
        self.assertIn("USB F", info.model)
        self.assertIn("Flash", info.model)

    def test_usb_detail_plain_model(self):
        outputs = [b"sdb 1 1 8000 0 disk\n", b"SanDisk Cruzer\n"]
        with patch("platform.system", return_value="Linux"), \
             patch("subprocess.check_output", side_effect=outputs):
            info = imager.Imager.imager_usb_detail("/dev/sdb")
        self.assertEqual(info.model, "SanDisk Cruzer")


class UnixInstalledDistroEncodingTests(unittest.TestCase):
    """#461: syslinux.cfg with non-UTF-8 bytes must not crash uninstall."""

    def test_list_installed_with_non_utf8_bytes(self):
        with tempfile.TemporaryDirectory() as mount:
            cfg_dir = os.path.join(mount, "multibootusb")
            os.makedirs(cfg_dir)
            with open(os.path.join(cfg_dir, "syslinux.cfg"), "wb") as fh:
                fh.write(b"#start Kali F\xf6\xf6\nMENU LABEL x\n#end Kali F\xf6\xf6\n")
            with patch.object(uninstall_distro.config, "usb_disk", "/dev/sdb1"), \
                 patch.object(uninstall_distro, "details",
                              return_value={"mount_point": mount}), \
                 patch.object(uninstall_distro.config, "usb_mount", mount):
                entries = uninstall_distro.install_distro_list()
        self.assertEqual(entries, ["Kali F\ufffd\ufffd\n"])
        self.assertEqual(len(entries), 1)


if __name__ == "__main__":
    unittest.main()