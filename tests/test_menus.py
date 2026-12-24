import fnmatch
import os
import re
import sys
import unittest
import zipfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MENUS_DIR = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus')
MENUS_ZIP = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'menus.zip')


def read_menu(relpath):
    with open(os.path.join(MENUS_DIR, *relpath.split('/')), encoding='utf-8') as f:
        return f.read()


def iso_globs(relpath):
    globs = []
    for line in read_menu(relpath).splitlines():
        m = re.match(r'\s*for isofile in (.+); do\s*$', line)
        if m:
            for g in m.group(1).split():
                if g.startswith('$isopath/'):
                    g = g[len('$isopath/'):]
                globs.append(g)
    return globs


def matching_menus(distro_dir, iso_name):
    matched = []
    for name in sorted(os.listdir(os.path.join(MENUS_DIR, distro_dir))):
        if not name.endswith('.cfg'):
            continue
        globs = iso_globs(distro_dir + '/' + name)
        if any(fnmatch.fnmatch(iso_name, g) for g in globs):
            matched.append(name)
    return matched


class MenusLayoutTests(unittest.TestCase):

    def test_menus_zip_matches_directory(self):
        on_disk = {}
        for dirpath, _dirnames, filenames in os.walk(MENUS_DIR):
            for name in filenames:
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, MENUS_DIR).replace(os.sep, '/')
                with open(full, 'rb') as f:
                    on_disk[rel] = f.read()
        with zipfile.ZipFile(MENUS_ZIP) as z:
            in_zip = {n: z.read(n) for n in z.namelist()
                      if not n.endswith('/')}
        self.assertEqual(sorted(on_disk), sorted(in_zip))
        # The archive was packed on Windows (CRLF); git checkouts on other
        # platforms may use LF, so compare after normalising line endings.
        def normalise(data):
            return data.replace(b'\r\n', b'\n')
        for name, data in on_disk.items():
            self.assertEqual(normalise(data), normalise(in_zip[name]), name)

    def test_ubuntu_2404_desktop_matches_menu(self):
        self.assertEqual(
            matching_menus('ubuntu.d', 'ubuntu-24.04-desktop-amd64.iso'),
            ['desktop-generic.cfg'])

    def test_ubuntu_2204_live_server_matches_menu(self):
        self.assertEqual(
            matching_menus('ubuntu.d', 'ubuntu-22.04.4-live-server-amd64.iso'),
            ['live-server-generic.cfg'])

    def test_debian_12_live_matches_exactly_one_menu(self):
        self.assertEqual(
            matching_menus('debian.d', 'debian-live-12.5.0-amd64-gnome.iso'),
            ['live-generic64.cfg'])

    def test_arch_menu_handles_modern_kernel_names(self):
        self.assertEqual(
            matching_menus('arch.d', 'archlinux-2024.10.01-x86_64.iso'),
            ['generic64.cfg'])
        content = read_menu('arch.d/generic64.cfg')
        for token in ('vmlinuz-linux', 'initramfs-linux.img',
                      '/arch/boot/x86_64/vmlinuz ', 'archiso.img'):
            self.assertIn(token, content)


if __name__ == '__main__':
    unittest.main()
