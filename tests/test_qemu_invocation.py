import os
import subprocess
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import qemu as qemu_mod


class _DummyContext:
    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _FakeQemu:
    """Minimal stand-in for the Qemu window (no QApplication needed)."""

    def __init__(self, path):
        self._path = path
        self.updated = []

    def find_qemu(self):
        return self._path

    def update_usb_mount(self, details):
        self.updated.append(details)


class QemuInvocationTests(unittest.TestCase):
    """#533: a QEMU path containing spaces must be passed as an argv list."""

    QEMU = (r'C:\Program Files (x86)\multibootusb\data\tools\qemu'
            r'\qemu-system-x86_64.exe')
    ISO = (r'C:\Users\Tester\Downloads\Windows 10 X64 Pro'
           r'\W10X64.PRO.ENU.SEP2020.ISO')

    def _run(self, fake, check_output):
        with patch.object(config, 'usb_disk', 'I:'), \
                patch.object(qemu_mod.platform, 'system',
                             return_value='Windows'), \
                patch.object(qemu_mod.os, 'chdir'), \
                patch.object(qemu_mod.os, 'getcwd', return_value='C:\\tmp'), \
                patch.object(qemu_mod.usb, 'UnmountedContext', _DummyContext), \
                patch.object(qemu_mod.subprocess, 'check_output', check_output), \
                patch.object(qemu_mod, 'log'):
            qemu_mod.Qemu.run_qemu(
                fake, '2048', ['-boot', 'd', '-cdrom', self.ISO],
                'ERROR: ISO Boot: qemu not found!',
                'Error...', 'Error booting ISO\nUnable to start QEMU.')

    def test_executable_with_spaces_is_first_unquoted_argv_element(self):
        fake = _FakeQemu(self.QEMU)
        check = MagicMock(return_value=b'')
        self._run(fake, check)
        check.assert_called_once()
        cmd = check.call_args[0][0]
        self.assertIsInstance(cmd, list)
        self.assertEqual(cmd[0], self.QEMU)
        self.assertFalse(cmd[0].startswith('"'))
        self.assertIn(self.ISO, cmd)
        self.assertNotIn('shell', check.call_args[1])
        # list2cmdline is what subprocess uses on Windows: the executable
        # path is quoted by Python, not by string concatenation.
        self.assertTrue(
            subprocess.list2cmdline(cmd).startswith('"' + self.QEMU + '"'))

    def test_ram_and_iso_arguments_are_kept_in_order(self):
        fake = _FakeQemu(self.QEMU)
        check = MagicMock(return_value=b'')
        self._run(fake, check)
        cmd = check.call_args[0][0]
        self.assertEqual(cmd[1:], ['-m', '2048', '-boot', 'd',
                                   '-cdrom', self.ISO])


if __name__ == '__main__':
    unittest.main()