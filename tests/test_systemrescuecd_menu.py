import os
import re
import unittest
import zipfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENUS_DIR = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus')
MENUS_ZIP = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus.zip')
MENU_REL = 'systemrescuecd.d/generic.cfg'
MENU_PATH = os.path.join(MENUS_DIR, 'systemrescuecd.d', 'generic.cfg')

VERSION_CHECK = ('if [ -e (loop)/sysresccd/boot/x86_64/vmlinuz ]; then')
BOOTOPTIONS_RE = re.compile(r'bootoptions="([^"]*)"')
MENUENTRY_RE = re.compile(r'menuentry\s+"([^"]+)"')


def read_menu():
    with open(MENU_PATH, encoding='utf-8') as f:
        return f.read().replace('\r\n', '\n')


def read_zip_menu():
    with zipfile.ZipFile(MENUS_ZIP) as z:
        return z.read(MENU_REL).decode('utf-8').replace('\r\n', '\n')


def split_version_branches(text):
    """Return (then_branch, else_branch) of the SystemRescueCD layout check."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip() == VERSION_CHECK:
            start = i + 1
            break
    if start is None:
        raise AssertionError('version check %r not found' % VERSION_CHECK)
    depth = 1
    else_at = None
    end = None
    for i in range(start, len(lines)):
        stripped = lines[i].split('#', 1)[0].strip()
        if stripped.startswith('if ') and stripped.endswith('then'):
            depth += 1
        elif stripped == 'fi':
            depth -= 1
            if depth == 0:
                end = i
                break
        elif stripped == 'else' and depth == 1:
            else_at = i
    if else_at is None or end is None:
        raise AssertionError('version check must have else/fi branches')
    return ('\n'.join(lines[start:else_at]),
            '\n'.join(lines[else_at + 1:end]))


class SystemRescueCDMenuTests(unittest.TestCase):

    def test_menu_branches_on_iso_layout(self):
        text = read_menu()
        self.assertIn(VERSION_CHECK, text)
        then_branch, else_branch = split_version_branches(text)
        self.assertTrue(then_branch.strip())
        self.assertTrue(else_branch.strip())

    def test_6x_branch_uses_archiso_kernel_and_initrd(self):
        then_branch, _ = split_version_branches(read_menu())
        self.assertIn('(loop)/sysresccd/boot/x86_64/vmlinuz', then_branch)
        self.assertIn('(loop)/sysresccd/boot/x86_64/sysresccd.img', then_branch)
        self.assertIn('linux (loop)/sysresccd/boot/x86_64/vmlinuz $bootoptions',
                      then_branch)
        self.assertIn('initrd (loop)/sysresccd/boot/x86_64/sysresccd.img',
                      then_branch)
        self.assertNotIn('linux16', then_branch)
        self.assertNotIn('/isolinux/rescue64', then_branch)
        self.assertNotIn('/isolinux/initram.igz', then_branch)

    def test_6x_branch_boot_options(self):
        then_branch, _ = split_version_branches(read_menu())
        options = BOOTOPTIONS_RE.findall(then_branch)
        self.assertTrue(options)
        for line in options:
            tokens = line.split()
            self.assertIn('img_dev=$imgdevpath', tokens)
            self.assertIn('img_loop=$iso_path', tokens)
            self.assertIn('archisobasedir=sysresccd', tokens)
        self.assertEqual(options[0],
                         'img_dev=$imgdevpath img_loop=$iso_path '
                         'archisobasedir=sysresccd scandelay=1')
        self.assertTrue(any('copytoram' in o.split() for o in options))
        self.assertTrue(any('nomodeset' in o.split() and 'vga=791' in o.split()
                            for o in options))
        self.assertTrue(any('setkmap=us' in o.split() for o in options))
        self.assertTrue(any('dostartx' in o.split() for o in options))

    def test_6x_branch_menu_titles(self):
        then_branch, _ = split_version_branches(read_menu())
        titles = MENUENTRY_RE.findall(then_branch)
        for title in ('Default boot options',
                      'All files cached to memory (copytoram)',
                      'Framebuffer console in high resolution',
                      'Do not ask for keyboard, use US keymap',
                      'Directly start the graphical environment'):
            self.assertIn(title, titles)

    def test_5x_branch_is_preserved(self):
        _, else_branch = split_version_branches(read_menu())
        self.assertIn('isoloop=$iso_path', else_branch)
        self.assertIn('(loop)/isolinux/rescue64', else_branch)
        self.assertIn('(loop)/isolinux/initram.igz', else_branch)
        self.assertIn('menuentry "Default boot options"', else_branch)
        self.assertIn('submenu "System Tools ->"', else_branch)

    def test_5x_branch_passes_extracted_subdir(self):
        text = read_menu()
        _, else_branch = split_version_branches(text)
        self.assertIn(
            'regexp --set=sysresccd_subdir "$isopath/(.*)[.]iso$" '
            '"$iso_path"', text)
        self.assertIn(
            'set sysresccd_subdir="/multibootusb/$sysresccd_subdir"', text)
        options = BOOTOPTIONS_RE.findall(else_branch)
        isoloop_options = [o for o in options
                           if 'isoloop=$iso_path' in o.split()]
        self.assertEqual(len(isoloop_options), 7)
        for line in isoloop_options:
            self.assertIn('subdir=$sysresccd_subdir', line.split())

    def test_menus_zip_entry_has_6x_branch(self):
        text = read_zip_menu()
        self.assertIn(VERSION_CHECK, text)
        then_branch, _ = split_version_branches(text)
        self.assertIn('(loop)/sysresccd/boot/x86_64/vmlinuz', then_branch)
        self.assertIn('archisobasedir=sysresccd', then_branch)

    def test_menus_zip_entry_matches_disk(self):
        self.assertEqual(read_menu(), read_zip_menu())


if __name__ == '__main__':
    unittest.main()