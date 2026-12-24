import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import install
from scripts import progressbar


class FakeProgressBar:
    def __init__(self, maxval=100):
        self.maxval = maxval
        self.updates = []

    def start(self):
        return self

    def update(self, value):
        self.updates.append(value)


class CopyIsoVerificationTests(unittest.TestCase):
    """#432: failed or truncated ISO copies must raise instead of reporting success."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dst_dir = os.path.join(self.tmp.name, "dst")
        os.makedirs(self.dst_dir)
        self.src = os.path.join(self.tmp.name, "demo.iso")
        with open(self.src, "wb") as fh:
            fh.write(b"x" * 4096)

    def test_linux_copy_returns_copied_path(self):
        with patch("platform.system", return_value="Linux"):
            copied = install.copy_iso(self.src, self.dst_dir)
        self.assertEqual(copied, os.path.join(self.dst_dir, "demo.iso"))
        self.assertEqual(os.path.getsize(copied), 4096)

    def test_linux_truncated_copy_raises(self):
        def short_copy(src, dst):
            with open(os.path.join(dst, os.path.basename(src)), "wb") as fh:
                fh.write(b"x" * 100)

        with patch("platform.system", return_value="Linux"), \
             patch.object(install.shutil, "copy", side_effect=short_copy):
            with self.assertRaises(IOError) as ctx:
                install.copy_iso(self.src, self.dst_dir)
        self.assertIn("Incomplete copy", str(ctx.exception))
        self.assertIn("expected 4096 bytes, got 100 bytes", str(ctx.exception))

    def test_windows_xcopy_failure_raises(self):
        result = SimpleNamespace(returncode=4)
        with patch("platform.system", return_value="Windows"), \
             patch.object(install.subprocess, "run", return_value=result):
            with self.assertRaises(IOError) as ctx:
                install.copy_iso(self.src, self.dst_dir)
        self.assertIn("exit code 4", str(ctx.exception))

    def test_windows_xcopy_success_copies_full_file(self):
        def fake_run(*args, **kwargs):
            with open(os.path.join(self.dst_dir, "demo.iso"), "wb") as fh:
                fh.write(b"x" * 4096)
            return SimpleNamespace(returncode=0)

        with patch("platform.system", return_value="Windows"), \
             patch.object(install.subprocess, "run", side_effect=fake_run):
            copied = install.copy_iso(self.src, self.dst_dir)
        self.assertEqual(os.path.getsize(copied), 4096)

    def test_windows_xcopy_missing_output_raises(self):
        with patch("platform.system", return_value="Windows"), \
             patch.object(install.subprocess, "run",
                          return_value=SimpleNamespace(returncode=0)):
            with self.assertRaises(IOError) as ctx:
                install.copy_iso(self.src, self.dst_dir)
        self.assertIn("Copied file not found", str(ctx.exception))


class InstallProgressErrorTests(unittest.TestCase):
    """#432: an error while installing must be re-raised to the caller."""

    def _run(self, target, bar):
        with patch.object(install, "details",
                          return_value={"mount_point": "/mnt/usb", "size_used": 0}), \
             patch.object(install, "iso_size", return_value=100), \
             patch.object(install, "install_distro", target), \
             patch.object(install.shutil, "disk_usage", return_value=(0, 0, 0)), \
             patch.object(progressbar, "ProgressBar", return_value=bar), \
             patch.object(install.config, "persistence", 0):
            install.install_progress()

    def test_install_progress_reraises_installer_error(self):
        def failing_install():
            raise IOError("Incomplete copy of demo.iso")

        bar = FakeProgressBar()
        with self.assertRaises(IOError) as ctx:
            self._run(failing_install, bar)
        self.assertIn("Incomplete copy", str(ctx.exception))

    def test_install_progress_success_does_not_raise(self):
        bar = FakeProgressBar()
        self._run(lambda: None, bar)
        self.assertEqual(install.config.percentage, 0)

    def test_failed_install_removes_partial_distro_directory(self):
        with tempfile.TemporaryDirectory() as mount:
            partial = os.path.join(mount, "multibootusb", "demo")

            def failing_install():
                os.makedirs(partial)
                with open(os.path.join(partial, "partial-file"), "wb") as fh:
                    fh.write(b"partial")
                raise IOError("Incomplete copy of demo.iso")

            with patch.object(install, "details",
                              return_value={"mount_point": mount, "size_used": 0}), \
                 patch.object(install, "iso_size", return_value=100), \
                 patch.object(install, "install_distro", failing_install), \
                 patch.object(install.shutil, "disk_usage", return_value=(0, 0, 0)), \
                 patch.object(progressbar, "ProgressBar",
                              return_value=FakeProgressBar()), \
                 patch.object(install.config, "usb_mount", mount), \
                 patch.object(install.config, "image_path",
                              os.path.join(mount, "demo.iso")), \
                 patch.object(install.config, "persistence", 0):
                with self.assertRaises(IOError):
                    install.install_progress()
            self.assertFalse(os.path.exists(partial))


if __name__ == "__main__":
    unittest.main()