import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import editor
from scripts import mbusb_gui


CFG = "/media/usb drive/O'Brien/multibootusb/syslinux.cfg"


def which_for(*names):
    available = set(names)

    def _which(name):
        return ('/usr/bin/' + name) if name in available else None

    return _which


class IsPrivilegedTests(unittest.TestCase):
    def test_euid_zero_is_privileged(self):
        self.assertTrue(editor.is_privileged({}, geteuid=lambda: 0))

    def test_normal_user_is_not_privileged(self):
        self.assertFalse(editor.is_privileged({}, geteuid=lambda: 1000))

    def test_sudo_user_marker_is_privileged(self):
        self.assertTrue(editor.is_privileged({'SUDO_USER': 'alice'},
                                             geteuid=lambda: 1000))

    def test_missing_geteuid_does_not_crash(self):
        with patch.object(editor.os, 'geteuid', None, create=True):
            self.assertFalse(editor.is_privileged({}, geteuid=None))


class EnvOverrideTests(unittest.TestCase):
    def test_multibootusb_editor_wins_over_visual_and_editor(self):
        env = {'MULTIBOOTUSB_EDITOR': 'nano',
               'VISUAL': 'vim', 'EDITOR': 'vi'}
        argv, error = editor.build_editor_command(
            CFG, env=env, system='Linux', privileged=True,
            which=which_for('nano', 'vim', 'vi'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['nano', CFG])

    def test_visual_wins_over_editor(self):
        env = {'VISUAL': 'vim', 'EDITOR': 'vi'}
        argv, error = editor.build_editor_command(
            CFG, env=env, system='Linux', privileged=False,
            which=which_for('vim', 'vi'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['vim', CFG])

    def test_editor_used_as_last_resort(self):
        env = {'EDITOR': 'vi'}
        argv, error = editor.build_editor_command(
            CFG, env=env, system='Linux', privileged=False,
            which=which_for('vi'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['vi', CFG])

    def test_editor_command_may_include_arguments(self):
        env = {'MULTIBOOTUSB_EDITOR': 'nano -w'}
        argv, error = editor.build_editor_command(
            CFG, env=env, system='Linux', privileged=True,
            which=which_for('nano'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['nano', '-w', CFG])

    def test_quoted_editor_path_with_spaces(self):
        env = {'MULTIBOOTUSB_EDITOR': '"/opt/my editor/edit" --wait'}
        argv, error = editor.build_editor_command(
            CFG, env=env, system='Linux', privileged=False,
            which=which_for('/opt/my editor/edit'), has_tty=False)
        self.assertIsNone(error)
        self.assertEqual(argv, ['/opt/my editor/edit', '--wait', CFG])

    def test_missing_env_command_reports_error(self):
        env = {'MULTIBOOTUSB_EDITOR': 'no-such-editor'}
        argv, error = editor.build_editor_command(
            CFG, env=env, system='Linux', privileged=True,
            which=which_for('nano', 'vi'), has_tty=True)
        self.assertIsNone(argv)
        self.assertIn('MULTIBOOTUSB_EDITOR', error)
        self.assertIn('no-such-editor', error)

    def test_missing_visual_command_names_the_variable(self):
        env = {'VISUAL': 'no-such-editor'}
        argv, error = editor.build_editor_command(
            CFG, env=env, system='Linux', privileged=False,
            which=which_for('nano'), has_tty=True)
        self.assertIsNone(argv)
        self.assertIn('VISUAL', error)

    def test_invalid_quoting_reports_error(self):
        env = {'MULTIBOOTUSB_EDITOR': 'nano "unterminated'}
        argv, error = editor.build_editor_command(
            CFG, env=env, system='Linux', privileged=True,
            which=which_for('nano'), has_tty=True)
        self.assertIsNone(argv)
        self.assertIn('MULTIBOOTUSB_EDITOR', error)


class RootSelectionTests(unittest.TestCase):
    def test_root_skips_desktop_launchers_and_picks_terminal_editor(self):
        queried = []

        def _which(name):
            queried.append(name)
            return '/usr/bin/' + name if name in ('xdg-open', 'nano', 'vim') else None

        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=True,
            which=_which, has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['nano', CFG])
        self.assertNotIn('xdg-open', queried)

    def test_root_with_only_gui_launchers_gets_clear_error(self):
        queried = []

        def _which(name):
            queried.append(name)
            return '/usr/bin/' + name if name in ('xdg-open', 'gedit', 'kate', 'kwrite') else None

        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=True,
            which=_which, has_tty=True)
        self.assertIsNone(argv)
        self.assertIn('MULTIBOOTUSB_EDITOR', error)
        self.assertNotIn('xdg-open', argv or [])
        for launcher in ('xdg-open', 'gedit', 'kate', 'kwrite'):
            self.assertNotIn(launcher, queried)

    def test_sudo_user_without_euid_zero_is_treated_as_root(self):
        argv, error = editor.build_editor_command(
            CFG, env={'SUDO_USER': 'alice'}, system='Linux',
            which=which_for('xdg-open', 'vim'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['vim', CFG])

    def test_root_falls_back_to_vi(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=True,
            which=which_for('vi'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['vi', CFG])


class NormalUserSelectionTests(unittest.TestCase):
    def test_normal_user_keeps_original_editor_order(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=False,
            which=which_for('xdg-open', 'gedit', 'nano'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['xdg-open', CFG])

    def test_normal_user_falls_through_missing_launchers(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=False,
            which=which_for('gedit', 'kate'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['gedit', CFG])

    def test_normal_user_never_picks_terminal_editor(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=False,
            which=which_for('nano', 'vim'), has_tty=True)
        self.assertIsNone(argv)
        self.assertIn('Installed editor is not supported', error)


class CommandConstructionTests(unittest.TestCase):
    def test_path_with_spaces_and_apostrophe_is_a_single_argument(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=False,
            which=which_for('xdg-open'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(len(argv), 2)
        self.assertEqual(argv[-1], CFG)
        self.assertIsInstance(argv, list)

    def test_env_arguments_keep_file_as_last_element(self):
        argv, error = editor.build_editor_command(
            CFG, env={'MULTIBOOTUSB_EDITOR': 'nano -w'},
            system='Linux', privileged=True, which=which_for('nano'),
            has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv[-1], CFG)
        self.assertEqual(argv[:2], ['nano', '-w'])


class TtyAndTerminalEmulatorTests(unittest.TestCase):
    def test_root_terminal_editor_runs_directly_with_tty(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=True,
            which=which_for('nano', 'x-terminal-emulator'), has_tty=True)
        self.assertIsNone(error)
        self.assertEqual(argv, ['nano', CFG])

    def test_root_without_tty_uses_terminal_emulator(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=True,
            which=which_for('nano', 'x-terminal-emulator'), has_tty=False)
        self.assertIsNone(error)
        self.assertEqual(argv, ['x-terminal-emulator', '-e', 'nano', CFG])

    def test_gnome_terminal_uses_double_dash(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=True,
            which=which_for('vim', 'gnome-terminal', 'xterm'), has_tty=False)
        self.assertIsNone(error)
        self.assertEqual(argv, ['gnome-terminal', '--', 'vim', CFG])

    def test_root_without_tty_or_emulator_reports_error(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Linux', privileged=True,
            which=which_for('nano'), has_tty=False)
        self.assertIsNone(argv)
        self.assertIn('MULTIBOOTUSB_EDITOR', error)

    def test_explicit_terminal_editor_without_tty_uses_emulator(self):
        argv, error = editor.build_editor_command(
            CFG, env={'MULTIBOOTUSB_EDITOR': 'nano'}, system='Linux',
            privileged=False, which=which_for('nano', 'xterm'), has_tty=False)
        self.assertIsNone(error)
        self.assertEqual(argv, ['xterm', '-e', 'nano', CFG])

    def test_explicit_gui_editor_is_not_wrapped(self):
        argv, error = editor.build_editor_command(
            CFG, env={'MULTIBOOTUSB_EDITOR': 'gedit'}, system='Linux',
            privileged=False, which=which_for('gedit', 'xterm'), has_tty=False)
        self.assertIsNone(error)
        self.assertEqual(argv, ['gedit', CFG])


class WindowsSelectionTests(unittest.TestCase):
    def test_windows_prefers_notepad_plus_plus(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Windows',
            which=which_for('notepad++.exe', 'notepad.exe'))
        self.assertIsNone(error)
        self.assertEqual(argv, ['notepad++.exe', CFG])

    def test_windows_falls_back_to_notepad(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Windows', which=which_for('notepad.exe'))
        self.assertIsNone(error)
        self.assertEqual(argv, ['notepad.exe', CFG])

    def test_windows_without_editor_reports_error(self):
        argv, error = editor.build_editor_command(
            CFG, env={}, system='Windows', which=which_for())
        self.assertIsNone(argv)
        self.assertIn('manually', error)


class GuiEditSyslinuxTests(unittest.TestCase):
    def test_popen_receives_argument_list_without_shell(self):
        cfg = os.path.join('/media/usb', 'multibootusb', 'syslinux.cfg')
        fake = MagicMock()
        with patch.object(mbusb_gui.config, 'usb_mount', '/media/usb'), \
                patch.object(mbusb_gui.os.path, 'exists', return_value=True), \
                patch.object(mbusb_gui.editor_mod, 'build_editor_command',
                             return_value=(['nano', cfg], None)) as build, \
                patch.object(mbusb_gui.subprocess, 'Popen',
                             return_value=MagicMock()) as popen, \
                patch.object(mbusb_gui, 'log'):
            mbusb_gui.AppGui.onedit_syslinux(fake)
        build.assert_called_once_with(cfg)
        popen.assert_called_once_with(['nano', cfg])

    def test_editor_error_is_shown_and_nothing_launched(self):
        cfg = os.path.join('/media/usb', 'multibootusb', 'syslinux.cfg')
        fake = MagicMock()
        with patch.object(mbusb_gui.config, 'usb_mount', '/media/usb'), \
                patch.object(mbusb_gui.os.path, 'exists', return_value=True), \
                patch.object(mbusb_gui.editor_mod, 'build_editor_command',
                             return_value=(None, 'set MULTIBOOTUSB_EDITOR')) as build, \
                patch.object(mbusb_gui.subprocess, 'Popen') as popen, \
                patch.object(mbusb_gui.QtWidgets.QMessageBox, 'information') as info, \
                patch.object(mbusb_gui, 'log'):
            mbusb_gui.AppGui.onedit_syslinux(fake)
        build.assert_called_once_with(cfg)
        popen.assert_not_called()
        info.assert_called_once()
        self.assertIn('MULTIBOOTUSB_EDITOR', info.call_args[0][2])


if __name__ == '__main__':
    unittest.main()