import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import persistence


class MkfsPersistenceCommandTests(unittest.TestCase):
    """#436: paths and volume names with spaces must not be shell-split."""

    def _run_linux(self, usb_mount='/media/user/USB 64 G',
                   image_path='/isos/ubuntu 20.04.iso',
                   distro='ubuntu', fname='casper-rw',
                   size=8 * 1024 * 1024, dd_rc=0, mkfs_rc=0):
        calls = []
        returncodes = [dd_rc, mkfs_rc]

        def fake_call(cmd, *args, **kwargs):
            calls.append((cmd, args, kwargs))
            return returncodes[min(len(calls) - 1, len(returncodes) - 1)]

        log = MagicMock()
        with patch.object(persistence.platform, 'system',
                          return_value='Linux'), \
                patch.object(config, 'usb_mount', usb_mount), \
                patch.object(config, 'image_path', image_path), \
                patch.object(config, 'distro', distro), \
                patch.object(persistence.subprocess, 'call',
                             side_effect=fake_call), \
                patch.object(persistence.gen, 'log', log):
            persistence.create_persistence_using_mkfs(fname, size)
        return calls, log

    def _run_windows(self, usb_mount='E:\\',
                     image_path='E:/isos/ubuntu 20.04.iso',
                     distro='ubuntu', fname='casper-rw',
                     size=8 * 1024 * 1024, dd_rc=0, mkfs_rc=0):
        calls = []
        runs = []

        def fake_call(cmd, *args, **kwargs):
            calls.append((cmd, args, kwargs))
            return dd_rc

        def fake_run(cmd, *args, **kwargs):
            runs.append((cmd, args, kwargs))
            return SimpleNamespace(returncode=mkfs_rc)

        def fake_resource_path(relpath):
            return os.path.join('C:\\Program Files (x86)\\multibootusb',
                                relpath)

        log = MagicMock()
        with patch.object(persistence.platform, 'system',
                          return_value='Windows'), \
                patch.object(config, 'usb_mount', usb_mount), \
                patch.object(config, 'image_path', image_path), \
                patch.object(config, 'distro', distro), \
                patch.object(persistence.gen, 'resource_path',
                             side_effect=fake_resource_path), \
                patch.object(persistence.subprocess, 'call',
                             side_effect=fake_call), \
                patch.object(persistence.subprocess, 'run',
                             side_effect=fake_run), \
                patch.object(persistence.gen, 'log', log):
            persistence.create_persistence_using_mkfs(fname, size)
        return calls, runs, log

    def test_linux_mount_point_with_spaces_passes_argument_lists(self):
        calls, _ = self._run_linux()
        self.assertEqual(len(calls), 2)
        expected_path = os.path.join('/media/user/USB 64 G', 'multibootusb',
                                     'ubuntu 20.04', 'casper-rw')

        dd_cmd, dd_args, dd_kwargs = calls[0]
        self.assertIsInstance(dd_cmd, list)
        self.assertEqual(dd_cmd, ['dd', 'if=/dev/zero',
                                  'of=' + expected_path,
                                  'bs=1M', 'count=8'])
        self.assertNotIn('shell', dd_kwargs)

        mkfs_cmd, mkfs_args, mkfs_kwargs = calls[1]
        self.assertIsInstance(mkfs_cmd, list)
        self.assertEqual(mkfs_cmd, ['mkfs.ext3', '-F', expected_path])
        self.assertNotIn('shell', mkfs_kwargs)

    def test_windows_tool_path_with_spaces_uses_list_and_answers_yes(self):
        calls, runs, _ = self._run_windows()
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(runs), 1)
        expected_path = os.path.join('E:\\', 'multibootusb',
                                     'ubuntu 20.04', 'casper-rw')

        dd_cmd, _, dd_kwargs = calls[0]
        self.assertIsInstance(dd_cmd, list)
        self.assertIn(' ', dd_cmd[0])
        self.assertTrue(dd_cmd[0].endswith('dd.exe'))
        self.assertEqual(dd_cmd[1:], ['if=/dev/zero', 'of=' + expected_path,
                                      'bs=1M', 'count=8'])
        self.assertNotIn('shell', dd_kwargs)

        mkfs_cmd, _, mkfs_kwargs = runs[0]
        self.assertIsInstance(mkfs_cmd, list)
        self.assertIn(' ', mkfs_cmd[0])
        self.assertTrue(mkfs_cmd[0].endswith('mke2fs.exe'))
        self.assertEqual(mkfs_cmd[1:], ['-b', '1024', '-L', 'casper-rw',
                                        expected_path])
        self.assertEqual(mkfs_kwargs.get('input'), b'y\n')
        self.assertNotIn('shell', mkfs_kwargs)

    def test_volume_name_with_spaces_is_a_single_argument(self):
        fname = os.path.join('LiveOS', 'overlay-USB 64 G-0123-4567')
        calls, runs, _ = self._run_windows(distro='centos', fname=fname)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(runs), 1)
        mkfs_cmd = runs[0][0]
        self.assertEqual(mkfs_cmd[1:5],
                         ['-b', '1024', '-L', 'overlay-USB 64 G-0123-4567'])
        expected_path = os.path.join('E:\\', 'multibootusb',
                                     'ubuntu 20.04', fname)
        self.assertEqual(mkfs_cmd[5], expected_path)
        self.assertEqual(calls[0][0][2], 'of=' + expected_path)

    def test_size_is_truncated_to_whole_mebibytes(self):
        size = 5 * 1024 * 1024 + 1024 * 1024 - 1  # 5.99 MiB
        calls, _ = self._run_linux(size=size)
        self.assertEqual(calls[0][0][-1], 'count=5')
        calls, _, _ = self._run_windows(size=size)
        self.assertEqual(calls[0][0][-1], 'count=5')

    def test_fedora_skips_mkfs_and_only_runs_dd(self):
        fname = os.path.join('LiveOS', 'overlay-USB 64 G-0123-4567')
        calls, log = self._run_linux(distro='fedora', fname=fname)
        self.assertEqual(len(calls), 1)
        self.assertIsInstance(calls[0][0], list)
        self.assertEqual(calls[0][0][0], 'dd')
        expected_path = os.path.join('/media/user/USB 64 G', 'multibootusb',
                                     'ubuntu 20.04', fname)
        self.assertEqual(calls[0][0][2], 'of=' + expected_path)
        text = '\n'.join(str(c.args[0]) for c in log.call_args_list)
        self.assertNotIn('Applying filesystem', text)

    def test_nonzero_return_codes_are_logged_without_raising(self):
        calls, log = self._run_linux(dd_rc=1, mkfs_rc=2)
        self.assertEqual(len(calls), 2)
        text = '\n'.join(str(c.args[0]) for c in log.call_args_list)
        self.assertIn('Failed to create persistence file', text)
        self.assertIn('Failed to apply filesystem', text)
        self.assertNotIn('Successfully created persistence file', text)
        self.assertNotIn('Successfully applied filesystem', text)

    def test_windows_mkfs_failure_is_logged_without_raising(self):
        calls, runs, log = self._run_windows(dd_rc=0, mkfs_rc=1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(runs), 1)
        text = '\n'.join(str(c.args[0]) for c in log.call_args_list)
        self.assertIn('Successfully created persistence file', text)
        self.assertIn('Failed to apply filesystem', text)
        self.assertNotIn('Successfully applied filesystem', text)

    def test_success_is_logged_for_dd_and_mkfs(self):
        _, log = self._run_linux()
        text = '\n'.join(str(c.args[0]) for c in log.call_args_list)
        self.assertIn('Successfully created persistence file', text)
        self.assertIn('Successfully applied filesystem', text)


if __name__ == '__main__':
    unittest.main()