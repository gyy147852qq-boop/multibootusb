import os
import re
import unittest
import zipfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENUS_DIR = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus')
MENUS_ZIP = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus.zip')
MENU_REL = 'pmagic.d/generic.cfg'
MENU_PATH = os.path.join(MENUS_DIR, 'pmagic.d', 'generic.cfg')

PC_GUARD = 'if [ "x${grub_platform}" == "xpc" ]; then'
BIOS_COMMANDS = ('linux16', 'initrd16')
UNIVERSAL_COMMANDS = ('linux', 'initrd')
MENUENTRY_RE = re.compile(r'menuentry\s+"([^"]+)"')


def read_menu():
    with open(MENU_PATH, encoding='utf-8') as f:
        return f.read().replace('\r\n', '\n')


def read_zip_menu():
    with zipfile.ZipFile(MENUS_ZIP) as z:
        return z.read(MENU_REL).decode('utf-8').replace('\r\n', '\n')


def scan_commands(text):
    """Yield (lineno, command, line, inside_pc_branch) for boot commands.

    Tracks nested ``if ... then`` / ``elif`` / ``else`` / ``fi`` blocks and
    reports whether the command is guarded by a grub_platform == pc check.
    """
    stack = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.split('#', 1)[0].strip()
        if not line:
            continue
        if line.startswith('if ') and line.endswith('then'):
            cond = line[:-4].strip()
            pc = 'grub_platform' in cond and '"xpc"' in cond
            stack.append([pc, False])
            continue
        if line.startswith('elif ') and line.endswith('then'):
            cond = line[:-4].strip()
            pc = 'grub_platform' in cond and '"xpc"' in cond
            if stack:
                stack[-1] = [pc, False]
            continue
        if line == 'else':
            if stack:
                stack[-1][1] = True
            continue
        if line == 'fi':
            if stack:
                stack.pop()
            continue
        cmd = line.split()[0]
        if cmd in BIOS_COMMANDS or cmd in UNIVERSAL_COMMANDS:
            guarded = any(pc and not in_else for pc, in_else in stack)
            yield lineno, cmd, line, guarded


def block_balance(text):
    """Return (leftover_open_if_blocks, premature_fi_count)."""
    depth = 0
    premature = 0
    for raw in text.splitlines():
        line = raw.split('#', 1)[0].strip()
        if line.startswith(('if ', 'elif ')) and line.endswith('then'):
            if line.startswith('if '):
                depth += 1
        elif line == 'fi':
            if depth:
                depth -= 1
            else:
                premature += 1
    return depth, premature


class PartedMagicMenuTests(unittest.TestCase):

    def test_linux16_entries_stay_pc_only(self):
        # GRUB EFI builds have no linux16/initrd16 commands, so every BIOS
        # entry in the Parted Magic menu must sit inside a pc branch (#375).
        commands = list(scan_commands(read_menu()))
        bios = [c for c in commands if c[1] in BIOS_COMMANDS]
        self.assertTrue(bios)
        unguarded = [c for c in bios if not c[3]]
        self.assertEqual(unguarded, [])

        efi_unguarded = [c for c in list(scan_commands(read_zip_menu()))
                         if c[1] in BIOS_COMMANDS and not c[3]]
        self.assertEqual(efi_unguarded, [])

    def test_bios_entries_are_kept_for_pc(self):
        text = read_menu()
        self.assertGreaterEqual(text.count(PC_GUARD), 2)
        titles = MENUENTRY_RE.findall(text)
        for title in ('Plop Boot Manager',
                      'Hardware Detection Tool (HDT)',
                      'Memtest86+',
                      'Super Grub Disk',
                      'Super Grub2 Disk',
                      'MHDD'):
            self.assertIn(title, titles)
        bios = [c for c in scan_commands(text) if c[1] in BIOS_COMMANDS]
        self.assertEqual(len(bios), 10)

    def test_universal_linux_initrd_entries_preserved(self):
        text = read_menu()
        titles = MENUENTRY_RE.findall(text)
        for title in ('Default settings (Runs from RAM)',
                      'Live with default settings',
                      'Alternate graphical server',
                      'Failsafe Settings',
                      'Clonezilla',
                      'Nwipe',
                      'Chntpw'):
            self.assertIn(title, titles)
        universal = [c for c in scan_commands(text)
                     if c[1] in UNIVERSAL_COMMANDS]
        self.assertEqual(len(universal), 20)
        in_pc_branch = [c for c in universal if c[3]]
        self.assertEqual(in_pc_branch, [])

    def test_menus_zip_entry_matches_disk(self):
        self.assertEqual(read_menu(), read_zip_menu())

    def test_menus_zip_entry_has_pc_guard(self):
        text = read_zip_menu()
        self.assertGreaterEqual(text.count(PC_GUARD), 2)
        self.assertIn('menuentry "Plop Boot Manager"', text)
        self.assertIn('menuentry "Clonezilla"', text)

    def test_pc_guard_blocks_are_balanced(self):
        self.assertEqual(block_balance(read_menu()), (0, 0))


if __name__ == '__main__':
    unittest.main()