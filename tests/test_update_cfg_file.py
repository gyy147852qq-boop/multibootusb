import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from unittest.mock import MagicMock, patch

from scripts.update_cfg_file import (
    AntixConfigTweaker, ConfigTweakerParam, DebianConfigTweaker,
    FedoraConfigTweaker, GentooConfigTweaker, OpenSuseLiveConfigTweaker,
    SalixConfigTweaker, UbuntuConfigTweaker, WifislaxConfigTweaker,
    fix_abspath)


ISO_NAME = 'ubuntu-24.04-desktop-amd64.iso'


def tune(content, persistence_size=0):
    params = ConfigTweakerParam(
        '/isos/' + ISO_NAME, '/multibootusb/' + ISO_NAME, persistence_size,
        '1234-ABCD', 'L:', 'L:', 'vfat')
    return UbuntuConfigTweaker('ubuntu', params).tweak(content)


class UbuntuConfigTweakerTests(unittest.TestCase):

    def test_modern_casper_entry_is_tweaked(self):
        content = ('menuentry "Try or Install Ubuntu" {\n'
                   '\tset gfxpayload=keep\n'
                   '\tlinux\t/casper/vmlinuz file=/cdrom/preseed/ubuntu.seed'
                   ' maybe-ubiquity quiet splash ---\n'
                   '\tinitrd\t/casper/initrd\n'
                   '}\n')
        out = tune(content)
        for token in ['ignore_bootid',
                      'live-media-path=/multibootusb/%s/casper' % ISO_NAME,
                      'cdrom-detect/try-usb=true',
                      'floppy.allowed_drive_mask=0',
                      'ignore_uuid',
                      'root=UUID=1234-ABCD']:
            self.assertIn(token, out)
        kernel_line = [l for l in out.splitlines() if 'vmlinuz' in l][0]
        self.assertTrue(kernel_line.endswith(' ---'))

    def test_legacy_boot_casper_entry_still_tweaked(self):
        content = ('label live\n'
                   '\tappend initrd=/casper/initrd boot=casper quiet --\n')
        out = tune(content)
        self.assertIn('ignore_bootid', out)
        self.assertIn('live-media-path=/multibootusb/%s/casper' % ISO_NAME, out)

    def test_persistence_params_added_for_modern_entry(self):
        content = ('menuentry "Try or Install Ubuntu" {\n'
                   '\tlinux\t/casper/vmlinuz quiet splash ---\n'
                   '}\n')
        out = tune(content, persistence_size=1024 * 1024 * 1024)
        self.assertIn(' persistent', out)
        self.assertIn('persistent-path=/multibootusb/' + ISO_NAME, out)

    def test_modern_entry_tweaked_after_abspath_rewrite(self):
        content = ('menuentry "Try or Install Ubuntu" {\n'
                   '\tlinux\t/casper/vmlinuz quiet splash ---\n'
                   '\tinitrd\t/casper/initrd\n'
                   '}\n')
        with patch('os.path.exists', MagicMock(return_value=False)), \
             patch('scripts.update_cfg_file.log', MagicMock()):
            rewritten = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                                    ISO_NAME, 'boot/grub/grub.cfg')
        self.assertIn('/multibootusb/%s/casper/vmlinuz' % ISO_NAME, rewritten)
        out = tune(rewritten)
        self.assertIn('ignore_bootid', out)
        self.assertIn('live-media-path=/multibootusb/%s/casper' % ISO_NAME, out)

    def test_unrelated_entry_is_untouched(self):
        content = 'label memtest\n\tlinux /boot/memtest86+.bin\n'
        self.assertEqual(tune(content), content)



def make_params(iso_name=ISO_NAME, distro_path=None, persistence_size=0,
                usb_fs_type='vfat', usb_mount='L:', usb_disk='L:',
                usb_uuid='1234-ABCD', usb_label='MULTIBOOT'):
    return ConfigTweakerParam(
        '/isos/' + iso_name,
        distro_path or ('/multibootusb/' + iso_name),
        persistence_size, usb_uuid, usb_mount, usb_disk, usb_fs_type,
        usb_label=usb_label)


class ConfigTweakerParamTests(unittest.TestCase):

    def test_iso_fname_and_distro_name_are_derived(self):
        p = make_params()
        self.assertEqual(p.iso_fname, ISO_NAME)
        self.assertEqual(p.distro_name, 'ubuntu-24.04-desktop-amd64')

    def test_distro_path_must_be_absolute(self):
        with self.assertRaises(AssertionError):
            ConfigTweakerParam('/isos/a.iso', 'relative/path', 0,
                               '1234-ABCD', 'L:', 'L:', 'vfat')


class FixAbspathEdgeCaseTests(unittest.TestCase):

    def test_boot_prefix_is_prepended_when_only_boot_path_exists(self):
        def exists(path):
            return path.replace('\\', '/').endswith('/boot/grub/grub.cfg')
        log = MagicMock()
        content = 'source /grub/grub.cfg\n'
        with patch('os.path.exists', side_effect=exists), \
                patch('scripts.update_cfg_file.log', log):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                              ISO_NAME, 'boot/grub/loopback.cfg')
        self.assertIn('/multibootusb/%s/boot/grub/grub.cfg' % ISO_NAME, out)
        self.assertTrue(any("Prepended '/boot/'" in str(c)
                            for c in log.call_args_list))

    def test_efi_suffix_is_stripped_when_plain_file_exists(self):
        def exists(path):
            return path.replace('\\', '/').endswith('/boot/grub/vmlinuz')
        log = MagicMock()
        content = 'chainloader /boot/grub/vmlinuz.efi\n'
        with patch('os.path.exists', side_effect=exists), \
                patch('scripts.update_cfg_file.log', log):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                              ISO_NAME, 'boot/grub/loopback.cfg')
        self.assertIn('/multibootusb/%s/boot/grub/vmlinuz' % ISO_NAME, out)
        self.assertNotIn('.efi', out)
        self.assertTrue(any("Removed '.efi'" in str(c)
                            for c in log.call_args_list))

    def test_cdrom_paths_are_left_untouched(self):
        content = 'linux /cdrom/casper/vmlinuz\n'
        with patch('os.path.exists', MagicMock(return_value=False)), \
                patch('scripts.update_cfg_file.log', MagicMock()):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                              ISO_NAME, 'boot/grub/grub.cfg')
        self.assertEqual(out, content)

    def test_commented_paths_are_left_untouched(self):
        content = '# linux /casper/vmlinuz quiet\n'
        with patch('os.path.exists', MagicMock(return_value=False)), \
                patch('scripts.update_cfg_file.log', MagicMock()):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                              ISO_NAME, 'boot/grub/grub.cfg')
        self.assertEqual(out, content)

    def test_init_param_is_left_untouched(self):
        content = 'append init=/sbin/init quiet\n'
        with patch('os.path.exists', MagicMock(return_value=False)), \
                patch('scripts.update_cfg_file.log', MagicMock()):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                              ISO_NAME, 'boot/grub/grub.cfg')
        self.assertEqual(out, content)

    def test_single_missing_path_is_logged_and_kept(self):
        log = MagicMock()
        content = 'linux /casper/vmlinuz quiet\n'
        with patch('os.path.exists', MagicMock(return_value=False)), \
                patch('scripts.update_cfg_file.log', log):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                              ISO_NAME, 'boot/grub/grub.cfg')
        self.assertIn('/multibootusb/%s/casper/vmlinuz' % ISO_NAME, out)
        self.assertTrue(any('is kept as is though it does not exist' in str(c)
                            and 'casper/vmlinuz' in str(c)
                            for c in log.call_args_list))

    def test_several_missing_paths_are_listed(self):
        log = MagicMock()
        content = 'linux /missing-a /missing-b\n'
        with patch('os.path.exists', MagicMock(return_value=False)), \
                patch('scripts.update_cfg_file.log', log):
            out = fix_abspath(content, '/usb/multibootusb/' + ISO_NAME,
                              ISO_NAME, 'boot/grub/grub.cfg')
        self.assertIn('/multibootusb/%s/missing-a' % ISO_NAME, out)
        self.assertIn('/multibootusb/%s/missing-b' % ISO_NAME, out)
        joined = '\n'.join(str(c) for c in log.call_args_list)
        self.assertIn('following paths are used as they are', joined)
        self.assertIn('/missing-a', joined)
        self.assertIn('/missing-b', joined)

    def test_content_without_paths_is_unchanged(self):
        with patch('os.path.exists', MagicMock(return_value=False)), \
                patch('scripts.update_cfg_file.log', MagicMock()):
            out = fix_abspath('linux quiet\n', '/usb/multibootusb/' + ISO_NAME,
                              ISO_NAME, 'boot/grub/grub.cfg')
        self.assertEqual(out, 'linux quiet\n')


class DebianConfigTweakerTests(unittest.TestCase):

    def test_live_entry_gets_bootid_and_live_media_path(self):
        content = ('label live\n'
                   '\tappend initrd=/live/initrd.img boot=live components'
                   ' quiet\n')
        out = DebianConfigTweaker('debian', make_params()).tweak(content)
        tokens = out.split()
        self.assertIn('ignore_bootid', tokens)
        self.assertIn('live-media-path=/multibootusb/%s/live' % ISO_NAME,
                      tokens)
        self.assertIn('boot=live', tokens)
        self.assertIn('components', tokens)

    def test_non_live_entry_is_untouched(self):
        content = 'append initrd=/live/initrd.img quiet\n'
        out = DebianConfigTweaker('debian', make_params()).tweak(content)
        self.assertEqual(out, content)

    def test_persistence_uses_debian_token(self):
        content = '\tappend initrd=/live/initrd.img boot=live quiet\n'
        params = make_params(persistence_size=1024 * 1024 * 1024)
        out = DebianConfigTweaker('debian', params).tweak(content)
        tokens = out.split()
        self.assertIn('persistence', tokens)
        self.assertIn('persistence-path=/multibootusb/%s' % ISO_NAME, tokens)
        self.assertNotIn('persistent', tokens)


class UbuntuTweakerExtraTests(unittest.TestCase):

    def test_live_media_pointer_is_rewritten_to_by_uuid(self):
        content = 'append boot=casper live-media=/dev/sdb1 quiet\n'
        out = UbuntuConfigTweaker('ubuntu', make_params()).tweak(content)
        tokens = out.split()
        self.assertIn('live-media=/dev/disk/by-uuid/1234-ABCD', tokens)
        self.assertIn('live-media-path=/multibootusb/%s/casper' % ISO_NAME,
                      tokens)

    def test_three_dashes_are_kept_as_last_token(self):
        content = ('menuentry "Ubuntu" {\n'
                   '\tlinux\t/casper/vmlinuz --- quiet splash\n'
                   '}\n')
        out = UbuntuConfigTweaker('ubuntu', make_params()).tweak(content)
        kernel_line = [l for l in out.splitlines() if 'vmlinuz' in l][0]
        self.assertTrue(kernel_line.endswith('---'))
        self.assertEqual(kernel_line.split().count('---'), 1)

    def test_gfxboot_ui_line_is_commented_out(self):
        content = 'ui gfxboot bootlogo\n'
        out = UbuntuConfigTweaker('ubuntu', make_params()).tweak(content)
        self.assertEqual(out, '#ui gfxboot bootlogo\n')


class FedoraConfigTweakerTests(unittest.TestCase):

    def make_fedora(self, content, with_treeinfo=False,
                    persistence_size=0):
        with tempfile.TemporaryDirectory() as mount:
            if with_treeinfo:
                distro_dir = os.path.join(mount, 'multibootusb', ISO_NAME)
                os.makedirs(distro_dir)
                with open(os.path.join(distro_dir, '.treeinfo'), 'w') as f:
                    f.write('[release]\n')
            params = make_params(persistence_size=persistence_size,
                                 usb_mount=mount)
            return FedoraConfigTweaker('fedora', params).tweak(content)

    def test_live_params_are_rewritten(self):
        content = ('append root=live:CDLABEL=Fedora-WS-Live-41'
                   ' rd.live.image rd.live.dir=LiveOS quiet\n')
        out = self.make_fedora(content)
        tokens = out.split()
        self.assertIn('root=live:UUID=1234-ABCD', tokens)
        self.assertIn('rd.live.dir=/multibootusb/%s/LiveOS' % ISO_NAME,
                      tokens)
        self.assertNotIn('root=live:CDLABEL=Fedora-WS-Live-41', tokens)

    def test_treeinfo_points_repo_and_stage2_at_installed_iso(self):
        content = ('append inst.stage2=hd:LABEL=Fedora rd.live.image'
                   ' quiet\n')
        out = self.make_fedora(content, with_treeinfo=True)
        tokens = out.split()
        self.assertIn('inst.stage2=hd:UUID=1234-ABCD:/multibootusb/%s'
                      % ISO_NAME, tokens)
        self.assertIn('inst.repo=hd:UUID=1234-ABCD:/multibootusb/%s/%s'
                      % (ISO_NAME, ISO_NAME), tokens)

    def test_persistence_adds_rw_and_overlay(self):
        content = 'append root=live:CDLABEL=Fedora rd.live.image ro quiet\n'
        out = self.make_fedora(
            content, persistence_size=1024 * 1024 * 1024)
        tokens = out.split()
        self.assertNotIn('ro', tokens)
        self.assertIn('rw', tokens)
        self.assertIn('rd.live.overlay=UUID=1234-ABCD', tokens)


class OpenSuseLiveConfigTweakerTests(unittest.TestCase):
    """Regression tests for upstream issue #421."""

    OPENSUSE_LIVE_ISO = ('openSUSE-Leap-15.0-KDE-Live-x86_64-'
                         'Snapshot21.14-Media.iso')

    # Entry shipped in boot/x86_64/loader/isolinux.cfg of that ISO.
    ISOLINUX_CFG = (
        'label openSUSE Leap 15.0 KDE Live\n'
        '    kernel linux\n'
        '    append initrd=initrd splash=silent quiet'
        ' root=live:CDLABEL=openSUSE_Leap_15.0_KDE_Live rd.live.image'
        ' rd.live.overlay.persistent rd.live.overlay.cowfs=ext4'
        ' showopts\n'
        'label Boot_from_Hard_Disk\n'
        '    localboot 0x80\n')

    def tweak(self, content=None, usb_label='MULTIBOOT'):
        params = make_params(iso_name=self.OPENSUSE_LIVE_ISO,
                             usb_label=usb_label)
        return OpenSuseLiveConfigTweaker(
            'opensuse-live', params).tweak(
                self.ISOLINUX_CFG if content is None else content)

    def test_kiwi_live_root_points_at_the_usb_label(self):
        out = self.tweak()
        tokens = out.split()
        self.assertIn('root=live:CDLABEL=MULTIBOOT', tokens)
        self.assertIn('rd.live.dir=/multibootusb/%s/LiveOS'
                      % self.OPENSUSE_LIVE_ISO, tokens)
        self.assertIn('rd.live.image', tokens)
        self.assertFalse(any(t.startswith('root=live:UUID=')
                             for t in tokens))
        self.assertNotIn('root=live:CDLABEL=openSUSE_Leap_15.0_KDE_Live',
                         tokens)
        self.assertNotIn('rd.live.overlay.persistent', tokens)
        self.assertIn('    localboot 0x80\n', out)

    def test_missing_or_unusable_usb_label_keeps_iso_root(self):
        for usb_label in ('', 'No_Label', 'MY USB'):
            tokens = self.tweak(usb_label=usb_label).split()
            self.assertIn('root=live:CDLABEL=openSUSE_Leap_15.0_KDE_Live',
                          tokens)
            self.assertNotIn('root=live:CDLABEL=MULTIBOOT', tokens)
            self.assertFalse(any('MY' in t for t in tokens))


class OpenSuseLiveCfgPipelineTests(unittest.TestCase):
    """#421: update_distro_cfg_files rewrites the openSUSE live cfg."""

    OPENSUSE_LIVE_ISO = ('openSUSE-Leap-15.0-KDE-Live-x86_64-'
                         'Snapshot21.14-Media.iso')

    def test_opensuse_live_cfg_is_tweaked_for_the_usb_label(self):
        from scripts import config, update_cfg_file
        iso_base = os.path.splitext(self.OPENSUSE_LIVE_ISO)[0]
        with tempfile.TemporaryDirectory() as mount:
            loader_dir = os.path.join(mount, 'multibootusb', iso_base,
                                      'boot', 'x86_64', 'loader')
            os.makedirs(loader_dir)
            cfg_path = os.path.join(loader_dir, 'isolinux.cfg')
            with open(cfg_path, 'w', encoding='utf-8') as f:
                f.write(OpenSuseLiveConfigTweakerTests.ISOLINUX_CFG)
            efi_dir = os.path.join(mount, 'EFI', 'BOOT')
            os.makedirs(efi_dir)
            # Recognised by gen.grub_efi_exist() so no EFI binary is copied.
            with open(os.path.join(efi_dir, 'bootx64.efi'), 'wb') as f:
                f.write(b'multibootusb\x00')
            iso_link = os.path.join(mount, self.OPENSUSE_LIVE_ISO)
            saved = (config.usb_mount, config.image_path)
            config.usb_mount = mount
            config.image_path = iso_link
            try:
                usb_details = {'uuid': '1234-ABCD', 'label': 'MULTIBOOT',
                               'mount_point': mount, 'file_system': 'vfat'}
                with patch.object(update_cfg_file, 'details',
                                  MagicMock(return_value=usb_details)), \
                     patch.object(update_cfg_file, 'update_mbusb_cfg_file'), \
                     patch.object(update_cfg_file.grub,
                                  'mbusb_update_grub_cfg'):
                    update_cfg_file.update_distro_cfg_files(
                        iso_link, 'L:', 'opensuse-live')
            finally:
                config.usb_mount, config.image_path = saved
            with open(cfg_path, encoding='utf-8') as f:
                tokens = f.read().split()
            self.assertIn('root=live:CDLABEL=MULTIBOOT', tokens)
            self.assertIn('rd.live.dir=/multibootusb/%s/LiveOS' % iso_base,
                          tokens)
            self.assertFalse(any(t.startswith('root=live:UUID=')
                                 for t in tokens))


class GentooConfigTweakerTests(unittest.TestCase):

    CONTENT = ('append root=/dev/ram0 real_root=/dev/sda1 cdroot_hash=abc'
               ' aufs slowusb quiet\n')

    def test_vfat_params_are_rewritten(self):
        with tempfile.TemporaryDirectory() as mount:
            out = GentooConfigTweaker(
                'gentoo', make_params(usb_mount=mount)).tweak(self.CONTENT)
        tokens = out.split()
        self.assertIn('real_root=UUID=1234-ABCD', tokens)
        self.assertIn('subdir=/multibootusb/%s' % ISO_NAME, tokens)
        self.assertIn('overlayfs', tokens)
        self.assertIn('slowusb', tokens)
        self.assertIn('cdroot_type=vfat', tokens)
        self.assertNotIn('aufs', tokens)
        self.assertFalse(any(t.startswith('cdroot_hash=') for t in tokens))
        self.assertFalse(any(t.startswith('loop=') for t in tokens))

    def test_non_vfat_filesystem_skips_cdroot_type(self):
        with tempfile.TemporaryDirectory() as mount:
            out = GentooConfigTweaker(
                'gentoo', make_params(usb_mount=mount,
                                      usb_fs_type='ext4')).tweak(self.CONTENT)
        self.assertFalse(any(t.startswith('cdroot_type=')
                             for t in out.split()))

    def test_loop_is_added_when_squashfs_is_installed(self):
        with tempfile.TemporaryDirectory() as mount:
            distro_dir = os.path.join(mount, 'multibootusb', ISO_NAME)
            os.makedirs(distro_dir)
            with open(os.path.join(distro_dir, 'image.squashfs'), 'w') as f:
                f.write('')
            out = GentooConfigTweaker(
                'gentoo', make_params(usb_mount=mount)).tweak(self.CONTENT)
        self.assertIn('loop=/multibootusb/%s/image.squashfs' % ISO_NAME,
                      out.split())


class WifislaxAndSalixTweakerTests(unittest.TestCase):

    def test_wifislax_adds_livemedia_and_expands_root(self):
        content = 'append fromiso=($root)/wifislax.iso quiet\n'
        out = WifislaxConfigTweaker(
            'wifislax', make_params()).tweak(content)
        tokens = out.split()
        self.assertIn('livemedia=1234-ABCD:/multibootusb/%s/%s'
                      % (ISO_NAME, ISO_NAME), tokens)
        self.assertIn('fromiso=/multibootusb/%s/wifislax.iso' % ISO_NAME,
                      tokens)
        self.assertNotIn('($root)', out)

    def test_salix_iso_path_is_rewritten(self):
        content = ('label live\n'
                   '\tappend initrd=/boot/initrd iso_path=/salix/x.sfs'
                   ' quiet\n')
        out = SalixConfigTweaker('salix', make_params()).tweak(content)
        self.assertIn('fromiso=/multibootusb/%s/%s initrd=/boot/initrd'
                      % (ISO_NAME, ISO_NAME), out)
        self.assertNotIn('iso_path', out)

    def test_salix_without_iso_path_is_unchanged(self):
        content = 'append initrd=/boot/initrd quiet\n'
        out = SalixConfigTweaker('salix', make_params()).tweak(content)
        self.assertEqual(out, content)


class AntixConfigTweakerTests(unittest.TestCase):

    def tweak(self, version_text):
        with tempfile.TemporaryDirectory() as mount:
            distro_dir = os.path.join(mount, 'multibootusb', ISO_NAME)
            os.makedirs(distro_dir)
            with open(os.path.join(distro_dir, 'version'), 'w') as f:
                f.write(version_text)
            return AntixConfigTweaker(
                'antix', make_params(usb_mount=mount)).tweak(
                    'append quiet\n')

    def test_modern_antix_gets_buuid_and_bdir(self):
        tokens = self.tweak('antiX-19.2_x64 Lenny\n').split()
        self.assertIn('buuid=1234-ABCD', tokens)
        self.assertIn('bdir=/multibootusb/%s/antiX' % ISO_NAME, tokens)

    def test_old_mx_gets_image_dir(self):
        tokens = self.tweak('MX-16.1_x64\n').split()
        self.assertIn('image_dir=/multibootusb/%s' % ISO_NAME, tokens)
        self.assertFalse(any(t.startswith('buuid=') for t in tokens))
if __name__ == '__main__':
    unittest.main()
