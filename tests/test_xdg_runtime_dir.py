import os
import stat
import tempfile
import unittest
from unittest import mock

from scripts import gen


class XdgRuntimeDirTests(unittest.TestCase):
    """gen.ensure_xdg_runtime_dir() (upstream #510 / #260)."""

    def test_non_linux_is_left_alone(self):
        env = {k: v for k, v in os.environ.items() if k != 'XDG_RUNTIME_DIR'}
        with mock.patch.object(gen.platform, 'system', return_value='Windows'), \
                mock.patch.dict(os.environ, env, clear=True):
            gen.ensure_xdg_runtime_dir()
            self.assertNotIn('XDG_RUNTIME_DIR', os.environ)

    def test_existing_value_is_preserved(self):
        with mock.patch.object(gen.platform, 'system', return_value='Linux'), \
                mock.patch.dict(os.environ,
                                {'XDG_RUNTIME_DIR': '/run/user/1000'}, clear=True):
            gen.ensure_xdg_runtime_dir()
            self.assertEqual(os.environ['XDG_RUNTIME_DIR'], '/run/user/1000')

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
