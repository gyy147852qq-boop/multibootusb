import os
import shutil
import stat
import tempfile
import unittest
from unittest import mock

from scripts import gen


def make_readonly(path):
    if os.name == 'nt':
        os.chmod(path, stat.S_IREAD)
    else:
        os.chmod(path, stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH)


def write_file(path, text='data'):
    parent = os.path.dirname(path)
    if not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, 'w') as f:
        f.write(text)


class CleanIsoCfgExtDirTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='mbusb_host_')
        self.addCleanup(self._cleanup_tmp)

    def _cleanup_tmp(self):
        for root, dirs, files in os.walk(self.tmp):
            for name in files:
                try:
                    os.chmod(os.path.join(root, name), stat.S_IWRITE | stat.S_IREAD)
                except OSError:
                    pass
            for name in dirs:
                try:
                    os.chmod(os.path.join(root, name), 0o777)
                except OSError:
                    pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_removes_nested_and_readonly_leftovers(self):
        # #423: a read-only leftover in %TEMP%\multibootusb made startup fail
        # in shutil.rmtree with PermissionError.
        cfg_dir = os.path.join(self.tmp, 'iso_cfg_ext_dir')
        write_file(os.path.join(cfg_dir, 'plain.txt'))
        write_file(os.path.join(cfg_dir, 'nested', 'deeper', 'file.cfg'))
        readonly = os.path.join(cfg_dir, 'readonly.cfg')
        write_file(readonly)
        make_readonly(readonly)
        nested_readonly = os.path.join(cfg_dir, 'nested', 'ro.txt')
        write_file(nested_readonly)
        make_readonly(nested_readonly)

        gen.clean_iso_cfg_ext_dir(cfg_dir)

        self.assertEqual(os.listdir(cfg_dir), [])

    def test_failed_entries_are_skipped_and_others_removed(self):
        cfg_dir = os.path.join(self.tmp, 'iso_cfg_ext_dir')
        bad_dir = os.path.join(cfg_dir, 'locked_dir')
        bad_file = os.path.join(cfg_dir, 'locked.cfg')
        write_file(os.path.join(bad_dir, 'inner.txt'))
        write_file(bad_file)
        write_file(os.path.join(cfg_dir, 'good.cfg'))
        write_file(os.path.join(cfg_dir, 'good_dir', 'inner.txt'))

        real_rmtree = shutil.rmtree
        real_remove = os.remove

        def fake_rmtree(path, *args, **kwargs):
            if os.path.basename(path.rstrip('\\/')) == 'locked_dir':
                raise PermissionError(13, 'locked', path)
            return real_rmtree(path, *args, **kwargs)

        def fake_remove(path):
            if os.path.basename(path) == 'locked.cfg':
                raise PermissionError(13, 'locked', path)
            return real_remove(path)

        with mock.patch('scripts.gen.shutil.rmtree', side_effect=fake_rmtree), \
                mock.patch('scripts.gen.os.remove', side_effect=fake_remove):
            gen.clean_iso_cfg_ext_dir(cfg_dir)

        self.assertTrue(os.path.exists(bad_dir))
        self.assertTrue(os.path.exists(bad_file))
        self.assertFalse(os.path.exists(os.path.join(cfg_dir, 'good.cfg')))
        self.assertFalse(os.path.exists(os.path.join(cfg_dir, 'good_dir')))


class PrepareHostDirTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='mbusb_home_')
        self.addCleanup(self._cleanup_tmp)

    def _cleanup_tmp(self):
        for root, dirs, files in os.walk(self.tmp):
            for name in files:
                try:
                    os.chmod(os.path.join(root, name), stat.S_IWRITE | stat.S_IREAD)
                except OSError:
                    pass
            for name in dirs:
                try:
                    os.chmod(os.path.join(root, name), 0o777)
                except OSError:
                    pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_prepare_host_dir_cleans_readonly_leftovers(self):
        home = os.path.join(self.tmp, 'multibootusb')
        write_file(os.path.join(home, 'syslinux', 'bin', 'syslinux4'))
        cfg_dir = os.path.join(home, 'iso_cfg_ext_dir')
        write_file(os.path.join(cfg_dir, 'old.cfg'))
        readonly = os.path.join(cfg_dir, 'readonly.cfg')
        write_file(readonly)
        make_readonly(readonly)
        write_file(os.path.join(cfg_dir, 'old_dir', 'sub', 'nested.cfg'))

        with mock.patch('scripts.gen.multibootusb_host_dir', return_value=home):
            gen.prepare_mbusb_host_dir()

        self.assertTrue(os.path.isdir(os.path.join(home, 'preference')))
        self.assertEqual(os.listdir(cfg_dir), [])


if __name__ == '__main__':
    unittest.main()