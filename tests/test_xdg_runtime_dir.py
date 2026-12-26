import os
import stat
import tempfile
import unittest
from unittest import mock

from scripts import gen


class XdgRuntimeDirTests(unittest.TestCase):
    """gen.ensure_xdg_runtime_dir() (upstream #510 / #260 / #188)."""

    def test_non_linux_is_left_alone(self):
        env = {k: v for k, v in os.environ.items() if k != 'XDG_RUNTIME_DIR'}
        with mock.patch.object(gen.platform, 'system', return_value='Windows'), \
                mock.patch.dict(os.environ, env, clear=True):
            gen.ensure_xdg_runtime_dir()
            self.assertNotIn('XDG_RUNTIME_DIR', os.environ)

    def test_existing_value_is_preserved(self):
        with mock.patch.object(gen.platform, 'system', return_value='Linux'), \
                mock.patch.object(gen, '_xdg_runtime_dir_usable',
                                  return_value=True), \
                mock.patch.dict(os.environ,
                                {'XDG_RUNTIME_DIR': '/run/user/1000'}, clear=True):
            gen.ensure_xdg_runtime_dir()
            self.assertEqual(os.environ['XDG_RUNTIME_DIR'], '/run/user/1000')

    def test_foreign_owned_runtime_dir_is_replaced(self):
        # #188: sudo keeps the desktop user's /run/user/1000 exported while
        # the process runs as root; replace it with a private directory.
        with tempfile.TemporaryDirectory() as tmp:
            foreign = os.path.join(tmp, 'run-user-1000')
            os.mkdir(foreign)
            real_stat = os.stat

            def fake_stat(path, *args, **kwargs):
                if str(path) == foreign:
                    return os.stat_result((stat.S_IFDIR | 0o700, 0, 0, 0,
                                           1000, 0, 0, 0, 0, 0))
                return real_stat(path, *args, **kwargs)

            with mock.patch.object(gen.platform, 'system', return_value='Linux'), \
                    mock.patch.object(gen.tempfile, 'gettempdir', return_value=tmp), \
                    mock.patch.object(gen.os, 'getuid', lambda: 0, create=True), \
                    mock.patch.object(gen.os, 'stat', fake_stat), \
                    mock.patch.dict(os.environ,
                                    {'XDG_RUNTIME_DIR': foreign}, clear=True):
                gen.ensure_xdg_runtime_dir()
                value = os.environ.get('XDG_RUNTIME_DIR')
                self.assertEqual(value, os.path.join(tmp, 'runtime-0'))
                self.assertTrue(os.path.isdir(value))

    def test_usable_runtime_dir_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(gen._xdg_runtime_dir_usable(tmp))
            missing = os.path.join(tmp, 'does-not-exist')
            self.assertTrue(gen._xdg_runtime_dir_usable(missing))
            regular_file = os.path.join(tmp, 'not-a-dir')
            with open(regular_file, 'w') as f:
                f.write('x')
            self.assertFalse(gen._xdg_runtime_dir_usable(regular_file))
            with mock.patch.object(gen.os, 'access', return_value=False):
                self.assertFalse(gen._xdg_runtime_dir_usable(tmp))

    def test_linux_creates_private_dir_when_unset(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {k: v for k, v in os.environ.items() if k != 'XDG_RUNTIME_DIR'}
            with mock.patch.object(gen.platform, 'system', return_value='Linux'), \
                    mock.patch.object(gen.tempfile, 'gettempdir', return_value=tmp), \
                    mock.patch.object(gen.os, 'getuid', lambda: 12345, create=True), \
                    mock.patch.dict(os.environ, env, clear=True):
                gen.ensure_xdg_runtime_dir()
                value = os.environ.get('XDG_RUNTIME_DIR')
                self.assertEqual(value, os.path.join(tmp, 'runtime-12345'))
                self.assertTrue(os.path.isdir(value))
                if os.name == 'posix':
                    self.assertEqual(stat.S_IMODE(os.stat(value).st_mode), 0o700)

    def test_missing_getuid_is_ignored(self):
        env = {k: v for k, v in os.environ.items() if k != 'XDG_RUNTIME_DIR'}
        with mock.patch.object(gen.platform, 'system', return_value='Linux'), \
                mock.patch.object(gen.os, 'getuid', None, create=True), \
                mock.patch.dict(os.environ, env, clear=True):
            gen.ensure_xdg_runtime_dir()  # must not raise
            self.assertNotIn('XDG_RUNTIME_DIR', os.environ)


if __name__ == '__main__':
    unittest.main()
