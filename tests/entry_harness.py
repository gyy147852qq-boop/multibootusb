#!/usr/bin/env python3
"""Run the ``multibootusb`` entry script against fake ``scripts.*`` modules.

Used by tests/test_entry.py so that option parsing and the ``main()`` dispatch
can be exercised without PyQt5, without admin rights and without touching any
storage device.

Single run::

    python tests/entry_harness.py <path-to-multibootusb> [entry options...]

Batch mode: feed a JSON list of ``{"args": [...], "admin": true,
"platform": "Windows"}`` objects on stdin and a JSON list of reports is
written to stdout.  Running each case with fresh fake modules keeps the
real ``scripts.*`` package (and therefore UAC / device code) out of the
process while avoiding one interpreter start per case.

Each report has the keys ``exit``, ``calls``, ``logs``, ``config`` and
``output``.
"""

import contextlib
import importlib.util
import io
import json
import os
import platform
import runpy
import sys
import types


def read_version(repo_root):
    with open(os.path.join(repo_root, 'data', 'version.txt'),
              encoding='utf-8') as f:
        return f.read().strip()


def load_config(repo_root):
    # Load the real scripts/config.py so the defaults match production.
    path = os.path.join(repo_root, 'scripts', 'config.py')
    spec = importlib.util.spec_from_file_location('scripts.config', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_case(entry, version, args, admin_flag, forced_platform):
    repo_root = os.path.dirname(entry)
    platform.system = lambda: forced_platform

    calls = []
    logs = []

    def record(name, result=None):
        def fn(*a, **kw):
            calls.append(name)
            return result
        return fn

    def log(*a, **kw):
        logs.append(' '.join(str(x) for x in a))

    config_mod = load_config(repo_root)

    pkg = types.ModuleType('scripts')
    pkg.__path__ = []
    sys.modules['scripts'] = pkg

    def make(name):
        mod = types.ModuleType('scripts.' + name)
        sys.modules['scripts.' + name] = mod
        setattr(pkg, name, mod)
        return mod

    sys.modules['scripts.config'] = config_mod
    setattr(pkg, 'config', config_mod)

    admin = make('admin')
    admin.isUserAdmin = lambda: (calls.append('admin.isUserAdmin')
                                 or admin_flag)
    admin.runAsAdmin = record('admin.runAsAdmin')

    gen = make('gen')
    gen.log = log
    gen.mbusb_version = lambda: version
    gen.ensure_xdg_runtime_dir = record('gen.ensure_xdg_runtime_dir')

    cli = make('mbusb_cli')
    cli.check_admin = record('check_admin', False)
    cli.cli_install_distro = record('cli_install_distro')
    cli.cli_uninstall_distro = record('cli_uninstall_distro')
    cli.cli_dd = record('cli_dd')
    cli.cli_install_syslinux = record('cli_install_syslinux')
    cli.log = log
    cli.print_version = record('print_version')

    osdriver = make('osdriver')
    osdriver.initialize = record('osdriver.initialize')

    usb = make('usb')
    usb.unmount = record('usb.unmount')
    usb.unmount_remounted_partitions = record('usb.unmount_remounted_partitions')
    usb.register_exit_cleanup = record('usb.register_exit_cleanup')

    debug = make('debug')
    debug.colors = types.SimpleNamespace(
        HEADER='', INFO='', WARNING='', FAIL='', ENDC='', OKGREEN='', BOLD='')

    gui = make('mbusb_gui')
    gui.main_gui = record('mbusb_gui.main_gui')

    sys.argv = [entry] + list(args)
    output = io.StringIO()
    exit_value = 0
    try:
        with contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(output):
            runpy.run_path(entry, run_name='__main__')
    except SystemExit as exc:
        exit_value = 0 if exc.code is None else exc.code
    except BaseException as exc:
        exit_value = 'exception: %s: %s' % (type(exc).__name__, exc)

    snapshot = {}
    for key in ('image_path', 'usb_disk', 'usb_mount', 'usb_uuid', 'usb_label',
                'persistence', 'debug', 'yes', 'cli_dd', 'cli_syslinux',
                'remounted_partitions'):
        snapshot[key] = getattr(config_mod, key, None)

    return {'exit': exit_value, 'calls': calls, 'logs': logs,
            'config': snapshot, 'output': output.getvalue()}


def main():
    entry = os.path.abspath(sys.argv[1])
    version = read_version(os.path.dirname(entry))
    if len(sys.argv) > 2 or sys.stdin is None or sys.stdin.isatty():
        args = sys.argv[2:]
        admin_flag = os.environ.get('MBUSB_HARNESS_ADMIN', '1') != '0'
        forced_platform = os.environ.get('MBUSB_HARNESS_PLATFORM', 'Windows')
        report = run_case(entry, version, args, admin_flag, forced_platform)
        print(json.dumps(report))
        return

    cases = json.loads(sys.stdin.read())
    reports = []
    for case in cases:
        reports.append(run_case(
            entry, version, case.get('args', []),
            case.get('admin', True), case.get('platform', 'Windows')))
    print(json.dumps(reports))


if __name__ == '__main__':
    main()