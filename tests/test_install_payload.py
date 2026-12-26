import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import config
from scripts import install


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class InstallDistroPayloadCopyTests(unittest.TestCase):
    """install_distro() must copy the real data/multibootusb payload when missing."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.usb = os.path.join(self.tmp.name, "usb")
        os.makedirs(self.usb)
        self.iso_path = os.path.join(self.tmp.name, "demo.iso")
        with open(self.iso_path, "wb") as fh:
            fh.write(b"iso")

    def _config(self):
        return patch.multiple(
            config,
            usb_mount=self.usb,
            usb_disk="",
            image_path=self.iso_path,
            distro="generic",
            persistence=0,
            status_text="",
        )

    def test_missing_payload_on_usb_is_copied_from_data_multibootusb(self):
        payload = os.path.join(self.tmp.name, "payload")
        os.makedirs(payload)
        with open(os.path.join(payload, "menu.lst"), "w") as fh:
            fh.write("default vesamenu.c32\n")

        requested = []

        def fake_resource(relative_path):
            requested.append(relative_path)
            if relative_path == os.path.join("data", "multibootusb"):
                return payload
            return None

        with patch.object(install, "resource_path", side_effect=fake_resource), \
             patch.object(install.iso, "iso_file_list", return_value=["casper/vmlinuz"]), \
             patch.object(install, "iso_extract_full") as extract, \
             patch.object(install, "isolinux_bin_path", return_value=False), \
             self._config():
            install.install_distro()

        self.assertEqual(requested, [os.path.join("data", "multibootusb")])
        self.assertTrue(os.path.isfile(os.path.join(self.usb, "multibootusb", "menu.lst")))
        extract.assert_called_once_with(self.iso_path, self.usb)

    def test_missing_payload_resource_raises_actionable_error(self):
        with patch.object(install, "resource_path", return_value=None), \
             patch.object(install.iso, "iso_file_list", return_value=[]), \
             self._config():
            with self.assertRaises(RuntimeError) as ctx:
                install.install_distro()

        message = str(ctx.exception)
        self.assertIn("data/multibootusb", message)
        self.assertIn("could not be found", message)
        self.assertIn("Reinstall MultiBootUSB", message)
        self.assertFalse(os.path.exists(os.path.join(self.usb, "multibootusb")))

    def test_existing_multibootusb_dir_is_kept_without_copying_payload(self):
        existing = os.path.join(self.usb, "multibootusb")
        os.makedirs(existing)
        with open(os.path.join(existing, "keep.txt"), "w") as fh:
            fh.write("keep")

        with patch.object(install, "resource_path",
                          side_effect=AssertionError("resource_path must not be called")), \
             patch.object(install.iso, "iso_file_list", return_value=["vmlinuz"]), \
             patch.object(install, "iso_extract_full"), \
             patch.object(install, "isolinux_bin_path", return_value=False), \
             self._config():
            install.install_distro()

        self.assertEqual(sorted(os.listdir(existing)), ["demo", "keep.txt"])
        self.assertFalse(os.path.exists(os.path.join(existing, "menu.lst")))

    def test_repository_ships_data_multibootusb_payload(self):
        payload = os.path.join(REPO_ROOT, "data", "multibootusb")
        self.assertTrue(os.path.isdir(payload))
        self.assertTrue(os.path.isfile(os.path.join(payload, "menu.lst")))


if __name__ == "__main__":
    unittest.main()