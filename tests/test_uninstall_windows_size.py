import os
import sys
import tempfile
import unittest
from collections import namedtuple
from contextlib import ExitStack
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import config
from scripts import uninstall_distro


Usage = namedtuple("usage", "total used free")


class FakeProgressBar:
    def __init__(self, maxval=100):
        self.updates = []

    def start(self):
        return self

    def update(self, value):
        self.updates.append(value)


class FakeUninstallThread:
    def __init__(self, *args, **kwargs):
        pass

    def start(self):
        pass

    def is_alive(self):
        return False


class WindowsUninstallProgressTests(unittest.TestCase):
    """Removing a Windows ISO must find its sources folder on case-sensitive filesystems."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.usb = self.tmp.name
        self.install_dir = os.path.join(self.usb, "multibootusb", "win10-enterprise")
        os.makedirs(self.install_dir)
        with open(os.path.join(self.install_dir, "multibootusb.cfg"),
                  "w", encoding="utf-8") as fh:
            fh.write("Windows\n")

    def _run_progress(self, disk_usage_side_effect, exists_side_effect=None):
        pbar = FakeProgressBar()
        patches = [
            patch.object(uninstall_distro, "details",
                         return_value={"mount_point": self.usb}),
            patch.object(uninstall_distro, "disk_usage",
                         side_effect=disk_usage_side_effect),
            patch.object(uninstall_distro, "UninstallThread", FakeUninstallThread),
            patch.multiple(config, usb_disk="E:", usb_mount=self.usb,
                           uninstall_distro_dir_name="win10-enterprise",
                           status_text="start", persistence=7, percentage=0),
            patch("scripts.progressbar.ProgressBar", return_value=pbar),
        ]
        if exists_side_effect is not None:
            patches.append(patch.object(uninstall_distro.os.path, "exists",
                                        side_effect=exists_side_effect))
        with ExitStack() as stack:
            for item in patches:
                stack.enter_context(item)
            uninstall_distro.uninstall_progress()
            return config.persistence, config.status_text

    def test_find_root_entry_matches_case_insensitively(self):
        os.makedirs(os.path.join(self.usb, "Sources"))
        self.assertEqual(
            uninstall_distro._find_root_entry(self.usb, "sources"),
            os.path.join(self.usb, "Sources"))
        self.assertIsNone(uninstall_distro._find_root_entry(self.usb, "SSTR"))
        self.assertIsNone(uninstall_distro._find_root_entry(
            os.path.join(self.usb, "missing"), "sources"))

    def test_progress_finds_lowercase_sources_on_case_sensitive_filesystem(self):
        sources = os.path.join(self.usb, "sources")
        os.makedirs(sources)
        with open(os.path.join(sources, "boot.wim"), "w") as fh:
            fh.write("wim")

        usage_calls = []
        real_exists = os.path.exists
        usb_entries = os.listdir(self.usb)

        def case_sensitive_exists(path):
            # Simulate a case-sensitive filesystem on Windows/macOS hosts too.
            if (os.path.dirname(str(path)) == self.usb and
                    os.path.basename(str(path)).lower() == "sources"):
                return os.path.basename(str(path)) in usb_entries
            return real_exists(path)

        def fake_disk_usage(path):
            usage_calls.append(path)
            if not real_exists(path):
                raise FileNotFoundError(path)
            name = os.path.basename(os.path.normpath(path)).lower()
            used = 50 if name == "sources" else 10
            return Usage(used * 2, used, used)

        persistence, status_text = self._run_progress(fake_disk_usage, case_sensitive_exists)

        self.assertIn(sources, usage_calls)
        self.assertNotIn(os.path.join(self.usb, "SSTR"), usage_calls)
        self.assertEqual(persistence, 0)
        self.assertEqual(status_text, "")

    def test_progress_falls_back_to_usb_usage_when_sources_is_missing(self):
        usage_calls = []
        real_exists = os.path.exists

        def fake_disk_usage(path):
            usage_calls.append(path)
            if not real_exists(path):
                raise FileNotFoundError(path)
            used = 10 if os.path.normpath(path) == os.path.normpath(self.usb) else 50
            return Usage(used * 2, used, used)

        persistence, status_text = self._run_progress(fake_disk_usage)

        self.assertIn(self.usb, usage_calls)
        self.assertNotIn(os.path.join(self.usb, "SSTR"), usage_calls)
        self.assertEqual(persistence, 0)
        self.assertEqual(status_text, "")


if __name__ == "__main__":
    unittest.main()