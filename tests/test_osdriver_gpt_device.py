import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import osdriver
from scripts import usb


class _FakePartedProcess:
    def __init__(self, stdout=b'', stderr=b'', returncode=0):
        self._stdout = stdout
        self._stderr = stderr
        self.returncode = returncode
        self.communicated = False
        self.waited = False

    def communicate(self):
        self.communicated = True
        return self._stdout, self._stderr

    def wait(self):
        self.waited = True
        return self.returncode


class LinuxGptDeviceTests(unittest.TestCase):
    """#380: parted must get /dev/null as stdin so it cannot hang on prompts.

    Inherited from upstream 77599ff: Linux.gpt_device() runs
    'parted <disk> -s print' through Popen(stdin=devnull) and communicate()
    instead of check_output(shell=True), which let parted read answers from
    the terminal when a sector size mismatch produced a warning question.
    """

    def _call(self, process, dev_name='/dev/sdb1'):
        popen_calls = []
        check_calls = []

        def fake_popen(cmd, **kwargs):
            popen_calls.append((cmd, kwargs))
            return process

        def fake_check_call(cmd):
            check_calls.append(cmd)
            return 0

        with mock.patch.object(osdriver.subprocess, 'Popen', fake_popen), \
                mock.patch.object(osdriver.subprocess, 'check_call',
                                  fake_check_call), \
                mock.patch.object(osdriver, 'log'):
            result = osdriver.Linux().gpt_device(dev_name)
        return result, popen_calls, check_calls

    def test_parted_gets_devnull_stdin_and_msdos_is_false(self):
        process = _FakePartedProcess(b'Partition Table: msdos\n')
        result, popen_calls, check_calls = self._call(process)
        self.assertFalse(result)
        cmd, kwargs = popen_calls[0]
        self.assertEqual(cmd, ['parted', '/dev/sdb', '-s', 'print'])
        self.assertIsNotNone(kwargs['stdin'])
        self.assertEqual(kwargs['stdin'].name, os.devnull)
        self.assertEqual(kwargs['stdout'], osdriver.subprocess.PIPE)
        self.assertEqual(kwargs['stderr'], osdriver.subprocess.PIPE)
        self.assertTrue(process.communicated)
        self.assertTrue(process.waited)
        self.assertEqual(check_calls, [['partprobe', '/dev/sdb']])

    def test_gpt_is_true(self):
        result, _, _ = self._call(
            _FakePartedProcess(b'Partition Table: gpt\n'))
        self.assertTrue(result)

    def test_uninitialized_table_raises(self):
        process = _FakePartedProcess(
            b'Error: /dev/sdb: unrecognised disk label\n')
        with self.assertRaises(RuntimeError) as ctx:
            self._call(process)
        self.assertIn('uninitialized', str(ctx.exception))
        self.assertTrue(process.communicated)

    def test_nonzero_exit_raises_with_parted_stderr(self):
        process = _FakePartedProcess(
            stderr=b"Error: Could not stat device /dev/sdb - No such file.\n",
            returncode=1)
        with mock.patch.dict(os.environ, {'LANG': 'en_US.UTF-8'}):
            with self.assertRaises(RuntimeError) as ctx:
                self._call(process)
        self.assertIn('Could not stat device /dev/sdb', str(ctx.exception))


class UsbGptDeviceDelegationTests(unittest.TestCase):

    def test_usb_gpt_device_delegates_to_osdriver(self):
        with mock.patch.object(usb.osdriver, 'gpt_device',
                               return_value=True) as gpt, \
                mock.patch.object(usb.gen, 'log'), \
                mock.patch.object(config, 'usb_gpt', ''):
            usb.gpt_device('/dev/sdc1')
            self.assertTrue(config.usb_gpt)
        gpt.assert_called_once_with('/dev/sdc1')


if __name__ == '__main__':
    unittest.main()