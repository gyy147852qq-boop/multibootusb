import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest
import warnings

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRY = os.path.join(REPO_ROOT, 'multibootusb')
HARNESS = os.path.join(REPO_ROOT, 'tests', 'entry_harness.py')
VERSION_FILE = os.path.join(REPO_ROOT, 'data', 'version.txt')
USAGE_MARKER = 'Usage: python3 multibootusb'


def clean_env(**extra):
    env = os.environ.copy()
    env['QT_QPA_PLATFORM'] = 'offscreen'
    env['PYTHONIOENCODING'] = 'utf-8'
    env.update(extra)
    return env


def run_script(*args):
    """Run the real entry script as a subprocess (no mocks)."""
    return subprocess.run(
        [sys.executable, ENTRY] + list(args), cwd=REPO_ROOT,
        capture_output=True, text=True, encoding='utf-8', errors='replace',
        timeout=120, env=clean_env())


# (args, admin, platform) combinations exercised through the harness.  They
# are all run in one subprocess (batch mode) to keep the suite fast.
HARNESS_CASES = [
    (('-v',), True),
    (('-h',), True),
    (('-c', '-i', r'D:\isos\ubuntu.iso', '-t', 'g:'), True),
    (('-c', '-y', '-i', 'a.iso,b.iso', '-t', '/dev/sdb1'), True),
    (('--command', '--yes', '--iso', 'x.iso,y.iso', '--target', 'g:',
      '--debug', '--persistence-size', '64'), True),
    (('-c', '-p', '512', '-i', 'a.iso', '-t', 'G:'), True),
    (('-c', '-r', '-i', 'x.iso', '-t', 'G:'), True),
    (('-c', '-s', '-t', 'G:'), True),
    (('-d', '-c', '-i', 'a.iso', '-t', 'G:'), True),
    (('-c', '-u', '-t', 'G:'), True),
    (('-c', '-u'), True),
    (('-c',), True),
    (('-c', '-i', 'a.iso'), True),
    (('-c', '-t', 'G:'), True),
    (('-i', 'a.iso', '-t', 'G:'), True),
    (('-c', '-i', 'a.iso', '-t', 'G:'), True),
    ((), True),
    (('-c', '-i', 'a.iso', '-t', 'G:'), False),
]


class EntryScriptProcessTests(unittest.TestCase):
    """-h/-v/import failures must not reach main() (and therefore no UAC)."""

    def test_help_flag_prints_usage_and_exit_2(self):
        proc = run_script('-h')
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn(USAGE_MARKER, proc.stdout)
        self.assertIn('-c or --command', proc.stdout)

    def test_version_flag_prints_version_and_exit_0(self):
        with open(VERSION_FILE, encoding='utf-8') as f:
            version = f.read().strip()
        proc = run_script('-v')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('multibootusb version: ' + version, proc.stdout)

    def test_unknown_option_prints_usage_and_exit_2(self):
        proc = run_script('--no-such-option')
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn(USAGE_MARKER, proc.stdout)

    def test_missing_dependency_prints_actionable_hint(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_scripts = os.path.join(tmp, 'scripts')
            os.makedirs(fake_scripts)
            with open(os.path.join(fake_scripts, '__init__.py'), 'w'):
                pass
            with open(os.path.join(fake_scripts, 'mbusb_cli.py'), 'w') as f:
                f.write("raise ImportError(\"No module named 'PyQt5'\")\n")
            code = ('import runpy, sys; sys.path.insert(0, sys.argv[1]); '
                    'runpy.run_path(sys.argv[2], run_name="__main__")')
            proc = subprocess.run(
                [sys.executable, '-c', code, tmp, ENTRY],
                cwd=tmp, capture_output=True, text=True, encoding='utf-8',
                errors='replace', timeout=120, env=clean_env())
        self.assertEqual(proc.returncode, 1)
        self.assertIn(
            'MultiBootUSB failed to load its Python dependencies: '
            "No module named 'PyQt5'", proc.stderr)
        self.assertIn('python -m pip install -e .', proc.stderr)
        self.assertIn('python3-dbus', proc.stderr)
        self.assertNotIn('NameError', proc.stderr)


class EntryOptionParsingTests(unittest.TestCase):
    """Parse CLI options and dispatch main() with fake scripts.* modules."""

    @classmethod
    def setUpClass(cls):
        payload = [{'args': list(args), 'admin': admin, 'platform': 'Windows'}
                   for args, admin in HARNESS_CASES]
        proc = subprocess.run(
            [sys.executable, HARNESS, ENTRY], cwd=REPO_ROOT,
            input=json.dumps(payload), capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=120,
            env=clean_env())
        if proc.returncode != 0:
            raise AssertionError('harness failed (%s):\n%s\n%s' % (
                proc.returncode, proc.stdout, proc.stderr))
        reports = json.loads(proc.stdout.strip().splitlines()[-1])
        cls.reports = {}
        for (args, admin), report in zip(HARNESS_CASES, reports):
            cls.reports[(args, admin)] = report

    def report(self, *args, admin=True):
        return self.reports[(tuple(args), admin)]

    def test_version_flag_does_not_elevate_or_run_main(self):
        for flag in ('-v',):
            report = self.report(flag)
            self.assertEqual(report['exit'], 0)
            self.assertIn('print_version', report['calls'])
            self.assertNotIn('admin.isUserAdmin', report['calls'])
            self.assertNotIn('admin.runAsAdmin', report['calls'])

    def test_help_flag_does_not_elevate_or_run_main(self):
        report = self.report('-h')
        self.assertEqual(report['exit'], 2)
        self.assertIn(USAGE_MARKER, report['output'])
        self.assertNotIn('admin.isUserAdmin', report['calls'])
        self.assertNotIn('admin.runAsAdmin', report['calls'])

    def test_install_single_iso_uppercases_windows_drive(self):
        report = self.report('-c', '-i', r'D:\isos\ubuntu.iso', '-t', 'g:')
        self.assertEqual(report['exit'], 0)
        self.assertEqual(report['config']['image_path'],
                         r'D:\isos\ubuntu.iso')
        self.assertEqual(report['config']['usb_disk'], 'G:')
        self.assertIn('osdriver.initialize', report['calls'])
        self.assertIn('cli_install_distro', report['calls'])
        self.assertNotIn('cli_dd', report['calls'])
        self.assertNotIn('mbusb_gui.main_gui', report['calls'])

    def test_comma_separated_isos_and_yes_flag(self):
        report = self.report('-c', '-y', '-i', 'a.iso,b.iso',
                             '-t', '/dev/sdb1')
        self.assertEqual(report['exit'], 0)
        self.assertEqual(report['config']['image_path'], ['a.iso', 'b.iso'])
        # Non drive-letter targets are left untouched.
        self.assertEqual(report['config']['usb_disk'], '/dev/sdb1')
        self.assertTrue(report['config']['yes'])
        self.assertIn('cli_install_distro', report['calls'])

    def test_long_options_behave_like_short_ones(self):
        report = self.report('--command', '--yes', '--iso', 'x.iso,y.iso',
                             '--target', 'g:', '--debug',
                             '--persistence-size', '64')
        self.assertEqual(report['exit'], 0)
        self.assertEqual(report['config']['image_path'], ['x.iso', 'y.iso'])
        self.assertEqual(report['config']['usb_disk'], 'G:')
        self.assertTrue(report['config']['yes'])
        self.assertTrue(report['config']['debug'])
        self.assertEqual(report['config']['persistence'],
                         64 * 1024 * 1024)
        self.assertTrue(any('=== DEBUG ENABLED ===' in line
                            for line in report['logs']))
        self.assertIn('cli_install_distro', report['calls'])

    def test_persistence_size_is_converted_to_bytes(self):
        report = self.report('-c', '-p', '512', '-i', 'a.iso', '-t', 'G:')
        self.assertEqual(report['exit'], 0)
        self.assertEqual(report['config']['persistence'],
                         512 * 1024 * 1024)
        self.assertIn('cli_install_distro', report['calls'])

    def test_raw_flag_dispatches_to_cli_dd(self):
        report = self.report('-c', '-r', '-i', 'x.iso', '-t', 'G:')
        self.assertEqual(report['exit'], 0)
        self.assertTrue(report['config']['cli_dd'])
        self.assertIn('cli_dd', report['calls'])
        self.assertNotIn('cli_install_distro', report['calls'])

    def test_syslinux_flag_dispatches_to_syslinux_installer(self):
        report = self.report('-c', '-s', '-t', 'G:')
        self.assertEqual(report['exit'], 0)
        self.assertTrue(report['config']['cli_syslinux'])
        self.assertIn('cli_install_syslinux', report['calls'])
        self.assertNotIn('cli_install_distro', report['calls'])

    def test_uninstall_flag_dispatches_to_uninstaller(self):
        report = self.report('-c', '-u', '-t', 'G:')
        self.assertEqual(report['exit'], 0)
        self.assertIn('cli_uninstall_distro', report['calls'])
        self.assertNotIn('cli_install_distro', report['calls'])

    def test_uninstall_without_target_shows_usage(self):
        report = self.report('-c', '-u')
        self.assertEqual(report['exit'], 2)
        self.assertIn("You must provide '-t' option",
                      '\n'.join(report['logs']))
        self.assertIn(USAGE_MARKER, report['output'])
        self.assertNotIn('cli_uninstall_distro', report['calls'])

    def test_command_without_any_option_shows_usage(self):
        report = self.report('-c')
        self.assertEqual(report['exit'], 2)
        self.assertIn('No option provided', '\n'.join(report['logs']))
        self.assertIn(USAGE_MARKER, report['output'])
        self.assertNotIn('cli_install_distro', report['calls'])

    def test_iso_without_target_shows_usage(self):
        report = self.report('-c', '-i', 'a.iso')
        self.assertEqual(report['exit'], 2)
        self.assertIn("'-i' and '-t' must be supplied together",
                      '\n'.join(report['logs']))
        self.assertNotIn('cli_install_distro', report['calls'])

    def test_target_without_iso_shows_usage(self):
        report = self.report('-c', '-t', 'G:')
        self.assertEqual(report['exit'], 2)
        self.assertIn("'-i' and '-t' must be supplied together",
                      '\n'.join(report['logs']))
        self.assertNotIn('cli_install_distro', report['calls'])

    def test_gui_mode_when_command_flag_omitted(self):
        for args in (('-i', 'a.iso', '-t', 'G:'), ()):
            report = self.report(*args)
            self.assertEqual(report['exit'], 0)
            self.assertIn('mbusb_gui.main_gui', report['calls'])
            self.assertNotIn('cli_install_distro', report['calls'])

    def test_short_debug_flag_sets_config_debug(self):
        report = self.report('-d', '-c', '-i', 'a.iso', '-t', 'G:')
        self.assertEqual(report['exit'], 0)
        self.assertTrue(report['config']['debug'])
        self.assertTrue(any('=== DEBUG ENABLED ===' in line
                            for line in report['logs']))
        self.assertIn('cli_install_distro', report['calls'])

    def test_windows_non_admin_relaunches_elevated_and_exits(self):
        report = self.report('-c', '-i', 'a.iso', '-t', 'G:', admin=False)
        self.assertEqual(report['exit'], 0)
        self.assertIn('admin.isUserAdmin', report['calls'])
        self.assertIn('admin.runAsAdmin', report['calls'])
        self.assertNotIn('cli_install_distro', report['calls'])

    def test_windows_admin_skips_elevation(self):
        report = self.report('-c', '-i', 'a.iso', '-t', 'G:', admin=True)
        self.assertEqual(report['exit'], 0)
        self.assertIn('admin.isUserAdmin', report['calls'])
        self.assertNotIn('admin.runAsAdmin', report['calls'])
        self.assertIn('cli_install_distro', report['calls'])

    def test_exit_cleanup_hook_runs_for_cli_and_gui(self):
        for args in (('-c', '-i', 'a.iso', '-t', 'G:'),
                     ('-i', 'a.iso', '-t', 'G:')):
            report = self.report(*args)
            self.assertEqual(report['exit'], 0)
            self.assertIn('usb.register_exit_cleanup', report['calls'])
            self.assertIn('usb.unmount_remounted_partitions',
                          report['calls'])


class EntryScriptRegressionTests(unittest.TestCase):
    """Startup regressions from #558/#568 (#395/#192 also referenced #550)."""

    LITERAL_TYPES = (str, bytes, int, float)

    def _source(self, path):
        with open(path, encoding='utf-8') as f:
            return f.read()

    def test_entry_script_has_no_is_literal_comparisons(self):
        tree = ast.parse(self._source(ENTRY))
        offenders = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Compare):
                continue
            operands = [node.left] + list(node.comparators)
            for op, left, right in zip(node.ops, operands, operands[1:]):
                if isinstance(op, (ast.Is, ast.IsNot)) and any(
                        type(side) is ast.Constant
                        and type(side.value) in self.LITERAL_TYPES
                        for side in (left, right)):
                    offenders.append('line %d: %s' % (node.lineno,
                                                      ast.unparse(node)))
        self.assertEqual(offenders, [])

    def test_entry_and_scripts_compile_without_syntax_warnings(self):
        scripts_dir = os.path.join(REPO_ROOT, 'scripts')
        paths = [ENTRY] + [
            os.path.join(scripts_dir, name)
            for name in sorted(os.listdir(scripts_dir))
            if name.endswith('.py')]
        for path in paths:
            with self.subTest(path=os.path.relpath(path, REPO_ROOT)):
                source = self._source(path)
                with warnings.catch_warnings():
                    warnings.simplefilter('error', SyntaxWarning)
                    compile(source, path, 'exec')

    def test_entry_script_imports_config_before_option_parsing(self):
        # config used to be undefined when the scripts.* import was swallowed
        # by a bare except ImportError (#558/#568, #253/#468).
        tree = ast.parse(self._source(ENTRY))
        imports_config = any(
            isinstance(node, ast.ImportFrom)
            and node.module == 'scripts'
            and any(alias.name == 'config' for alias in node.names)
            for node in ast.walk(tree))
        self.assertTrue(imports_config)
        handled = any(
            isinstance(node, ast.Try)
            and any(isinstance(handler.type, ast.Name)
                    and handler.type.id == 'ImportError'
                    for handler in node.handlers)
            for node in ast.walk(tree))
        self.assertTrue(handled)


if __name__ == '__main__':
    unittest.main()