#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Name:     editor.py
# Purpose:  Choose and launch an external editor for multibootusb config files
# Licence:  This file is a part of multibootusb package. You can redistribute it or modify
# under the terms of GNU General Public License, v.2 or above
"""Editor selection helpers for the GUI (upstream issue #484).

Under ``sudo`` the old flow picked ``xdg-open`` from
``config.editors_linux``; ``xdg-open`` then tried to start Kate as root,
which refuses to run with elevated privileges ("Executing Kate with sudo is
not possible...").  These helpers let the user override the editor through
``MULTIBOOTUSB_EDITOR`` (or ``VISUAL`` / ``EDITOR``) and, when running as
root without an override, fall back to a terminal editor (nano, vim, ...)
instead of a desktop launcher.
"""

import os
import platform
import shlex
import shutil
import sys

from . import config

# Environment variables checked in this order of precedence.
EDITOR_ENV_VARS = ('MULTIBOOTUSB_EDITOR', 'VISUAL', 'EDITOR')

# Terminal editors that work as root.
TERMINAL_EDITORS = ('nano', 'sensible-editor', 'vim', 'vi', 'nvim', 'mcedit')

# Terminal emulators used when no TTY is attached (GUI started from a menu).
TERMINAL_EMULATORS = ('x-terminal-emulator', 'gnome-terminal', 'konsole',
                      'xfce4-terminal', 'xterm')


def is_privileged(env=None, geteuid=None):
    """Return True when the process runs as root or under sudo."""
    if env is None:
        env = os.environ
    if geteuid is None:
        geteuid = getattr(os, 'geteuid', None)
    if geteuid is not None and geteuid() == 0:
        return True
    return bool(env.get('SUDO_USER'))


def editor_from_env(env=None, which=None):
    """Return ``(argv, error)`` from MULTIBOOTUSB_EDITOR / VISUAL / EDITOR.

    ``(None, None)`` means no override was configured; ``(None, error)``
    means an override was configured but can not be used (bad quoting or
    the command is not installed).
    """
    if env is None:
        env = os.environ
    if which is None:
        which = shutil.which
    for var in EDITOR_ENV_VARS:
        value = (env.get(var) or '').strip()
        if not value:
            continue
        try:
            argv = shlex.split(value)
        except ValueError as exc:
            return None, (
                "The editor configured in %s ('%s') is not a valid command (%s).\n"
                "Set %s to an installed editor, for example nano or vi."
                % (var, value, exc, EDITOR_ENV_VARS[0]))
        if not argv:
            continue
        if which(argv[0]) is None:
            return None, (
                "The editor configured in %s ('%s') was not found.\n"
                "Install it or set %s to an available editor, for example nano or vi."
                % (var, argv[0], EDITOR_ENV_VARS[0]))
        return argv, None
    return None, None


def _first_available(names, which):
    for name in names:
        if which(name):
            return name
    return None


def _terminal_command(emulator, argv):
    """Return the command line that runs *argv* inside *emulator*."""
    if os.path.basename(emulator) == 'gnome-terminal':
        return [emulator, '--'] + argv
    return [emulator, '-e'] + argv


def _has_tty():
    try:
        return bool(sys.stdin.isatty() and sys.stdout.isatty())
    except (AttributeError, ValueError):
        return False


def build_editor_command(sys_cfg_file, env=None, system=None, privileged=None,
                         which=None, has_tty=None, gui_editors=None,
                         terminal_editors=None, terminal_emulators=None):
    """Return ``(argv, error)`` for opening *sys_cfg_file* in an editor.

    ``argv`` is a ready-to-use argument list (never a shell string), so
    paths containing spaces or quotes are passed through untouched.
    ``error`` is a user-facing message when no editor could be chosen.
    """
    if system is None:
        system = platform.system()
    if which is None:
        which = shutil.which
    if terminal_editors is None:
        terminal_editors = TERMINAL_EDITORS
    if terminal_emulators is None:
        terminal_emulators = TERMINAL_EMULATORS
    if gui_editors is None:
        if system == 'Linux':
            gui_editors = config.editors_linux
        else:
            gui_editors = config.editors_win

    if system != 'Linux':
        editor = _first_available(gui_editors, which)
        if not editor:
            return None, (
                'Sorry. Installed editor is not supported by multibootusb\n'
                'Edit ' + sys_cfg_file + ' manually.\n')
        return [editor, sys_cfg_file], None

    # 1) Explicit override always wins.
    argv, error = editor_from_env(env, which)
    if error:
        return None, error
    if argv:
        return _with_terminal_if_needed(argv, sys_cfg_file, which, has_tty,
                                        terminal_emulators)

    if privileged is None:
        privileged = is_privileged(env)

    if privileged:
        # 2) root / sudo: desktop launchers (xdg-open, gedit, kate, kwrite)
        #    refuse to run as root, so only consider terminal editors.
        editor = _first_available(terminal_editors, which)
        if not editor:
            return None, (
                'Running as root: graphical editors (xdg-open, gedit, kate, kwrite) '
                'refuse to start with elevated privileges.\n'
                'No terminal editor such as nano or vi was found.\n'
                'Set ' + EDITOR_ENV_VARS[0] + ' to an editor you have installed '
                '(for example ' + EDITOR_ENV_VARS[0] + '=nano), or edit '
                + sys_cfg_file + ' manually.\n')
        return _with_terminal_if_needed([editor], sys_cfg_file, which, has_tty,
                                        terminal_emulators)

    # 3) Normal user: original desktop editor list.
    editor = _first_available(gui_editors, which)
    if not editor:
        return None, (
            'Sorry. Installed editor is not supported by multibootusb\n'
            'Edit ' + sys_cfg_file + ' manually.\n')
    return [editor, sys_cfg_file], None


def _with_terminal_if_needed(argv, sys_cfg_file, which, has_tty, terminal_emulators):
    """Append the file to *argv*; wrap terminal editors in an emulator if no TTY.

    Returns ``(argv, error)``.  Terminal editors need a controlling terminal;
    when the GUI was started without one (e.g. from a desktop menu), run the
    editor inside an available terminal emulator instead.
    """
    command = list(argv) + [sys_cfg_file]
    if os.path.basename(argv[0]) not in TERMINAL_EDITORS:
        return command, None
    if has_tty is None:
        has_tty = _has_tty()
    if has_tty:
        return command, None
    emulator = _first_available(terminal_emulators, which)
    if not emulator:
        return None, (
            sys_cfg_file + ' needs a terminal editor (' + argv[0] + '), but no '
            'terminal is available and no terminal emulator was found.\n'
            'Start multibootusb from a terminal, or set ' + EDITOR_ENV_VARS[0]
            + ' to a graphical editor (for example ' + EDITOR_ENV_VARS[0]
            + '=gedit), or edit the file manually.\n')
    return _terminal_command(emulator, command), None