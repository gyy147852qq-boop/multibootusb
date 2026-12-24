import os
import re
import unittest
import zipfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENUS_DIR = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus')
MENUS_ZIP = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus.zip')
TAILS_DIR = os.path.join(MENUS_DIR, 'tails.d')

BOOTOPTIONS_RE = re.compile(r'bootoptions="([^"]*)"')


def read_text(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def bootoptions(text):
    return BOOTOPTIONS_RE.findall(text)


class TailsMenuTests(unittest.TestCase):

    def test_tails_menus_drop_union_aufs(self):
        # Tails 5.x rejects union=aufs in the live-boot cmdline and drops to
        # a BusyBox shell with "unable to find a live medium containing a
        # live file system" (#559).
        for name in sorted(os.listdir(TAILS_DIR)):
            if not name.endswith('.cfg'):
                continue
            options = bootoptions(read_text(os.path.join(TAILS_DIR, name)))
            self.assertTrue(options, name)
            for line in options:
                self.assertNotIn('union=aufs', line.split(), name)

    def test_tails_generic64_keeps_required_boot_options(self):
        options = bootoptions(read_text(os.path.join(TAILS_DIR, 'generic64.cfg')))
        self.assertEqual(len(options), 2)
        for line in options:
            tokens = line.split()
            self.assertIn('findiso=$iso_path', tokens)
            self.assertIn('boot=live', tokens)
            self.assertIn('module=Tails', tokens)
            self.assertIn('page_poison=1', tokens)
            # leftover double spaces after dropping union=aufs were tidied
            self.assertNotIn('  ', line)

    def test_menus_zip_tails_menu_has_no_union_aufs(self):
        with zipfile.ZipFile(MENUS_ZIP) as z:
            data = z.read('tails.d/generic64.cfg').decode('utf-8')
        options = bootoptions(data)
        self.assertEqual(len(options), 2)
        for line in options:
            self.assertNotIn('union=aufs', line.split())

    def test_menus_zip_tails_menu_matches_disk(self):
        on_disk = read_text(os.path.join(TAILS_DIR, 'generic64.cfg'))
        with zipfile.ZipFile(MENUS_ZIP) as z:
            in_zip = z.read('tails.d/generic64.cfg').decode('utf-8')
        self.assertEqual(on_disk.replace('\r\n', '\n'),
                         in_zip.replace('\r\n', '\n'))


if __name__ == '__main__':
    unittest.main()