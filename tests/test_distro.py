import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock as MM, patch, mock_open

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import distro
from scripts import gen

class DistoDetection(unittest.TestCase):

    def distro(self, isobin_exists, filelist_in_iso, input_text):
        mock_isobin_exists = MM(return_value=isobin_exists)
        mock_iso_list = MM(return_value=filelist_in_iso)
        mock_os_walk = MM(return_value=[('/', [], ['grub.cfg'])])
        @patch('scripts.iso.isolinux_bin_exist', mock_isobin_exists)
        @patch('os.walk', mock_os_walk)
        @patch('scripts._7zip.list_iso', mock_iso_list)
        @patch('builtins.open', mock_open(read_data=input_text))
        def test_when_isolinux_bin_is_available():
            return (distro.distro('{iso-cfg-dir}', 'ProDOS2.iso'))
        return test_when_isolinux_bin_is_available()


    def test_filebased_detection(self):
        test_inputs = [
            ('f4ubcd',         '',                 ['f4ubcd']),
            ('memdisk_iso',    '',                 []),
            ('memdisk_iso',    'debian-installer', ['casper']),
            ('debian-install', 'debian-installer', []),
            ('alpine',         '',                 ['alpine-release']),
            ('memdisk_iso',    '',                 ['']),
            ]
        for expected_distro, input_texts, file_list in test_inputs:
            for input_text in input_texts.split('|'):
                distro = self.distro(True, file_list, input_text)
                assert distro==expected_distro, (
                    "From \"%s&%s\", '%s' is expected but got '%s'" %
                    (input_text, file_list, expected_distro, distro))


    def test_detection_with_isobin(self):
        test_inputs = [
            ('parted-magic', 'pmagic|partedmagic',       True),
            ('memdisk_iso',  'pmagic|partedmagic',       False),
            ('debian',       'boot=live',                True),
            ('memdisk_iso',  'boot=live',                False),
            ('sms',          'sms.jpg|vector |autoexec', True),
            ('memdisk_iso',  'sms.jpg|vector |autoexec', False),
            ]
        for expected_distro, input_texts, isobin_exists in test_inputs:
            for input_text in input_texts.split('|'):
                distro = self.distro(isobin_exists, [], input_text)
                assert distro==expected_distro, (
                    "From \"%s&isobin=%s\", '%s' is expected but got '%s'" %
                    (input_text, isobin_exists, expected_distro, distro))


    def test_detection_isobin_agnostic(self):
        test_inputs = [
            ('ubcd',            'ubcd'),
            ('sgrubd2',         'Super Grub Disk'),
            ('hbcd',            'hbcd'),
            ('systemrescuecd',  'systemrescuecd'),
            ('mageialive',      'mgalive'),
            ('arch',            'archisolabel|misolabel|parabolaisolabel'),
            ('chakra',          'chakraisolabel'),
            ('kaos',            'kdeosisolabel'),
            ('memdisk_iso',     'grml'),
            ('grml',            'grml live-media-path=/dev/sda1'),
            ('solydx',          'solydx'),
            ('knoppix',         'knoppix'),
            ('fedora',          'root=live:CDLABEL=|redcore'),
            ('redhat',          'redhat'),
            ('slitaz',          'slitaz|dban |ophcrack|tinycore'
             '|rescue.cpi|xpud|untangle|4mlinux|partition wizard'
             '|android-x86.png|riplinux|lebel dummy'
             '|http://pogostick.net/~pnh/ntpasswd/|AVG Rescue CD'
             '|AntivirusLiveCD|lkrn|Nanolinux|OSForensics'
             '|minimal Slackware|Slackware-HOWTO'),
            ('opensuse-install', 'class opensuse'),
            ('ubuntu',           'boot=casper'),
            ('wifislax',         'wifislax'),
            ('slax',             'slax'),
            ('antix',            'antix'),
            ('porteus',          'porteus'),
            ('pclinuxos',        'livecd=livecd|PCLinuxOS'),
            ('gentoo',           'looptype=squashfs|http://dee.su/liberte'),
            ('finnix',           'finnix'),
            ('wifiway',          'wifiway'),
            ('puppy',            'puppy|quirky|fatdog|slacko|xenialpup'),
            ('ipcop',            'ipcop'),
            ('ipfire',           'ipfire'),
            ('zenwalk',          'zenwalk|slack|salix'),
            ('salix-live',       'zenwalk live|live slack|live salix'),
            ('zenwalk',          'zenwalk|slack|salix'),
            ('puppy',            'zenwalk slacko|slacko slack'),
            ('ubuntu-server',    'ubuntu server'),
            ('centos',           'root=live:CDLABEL=CentOS'),
            ('centos-install',   'Install CentOS'),
            ('centos',           'CentOS'),
            ('trinity-rescue',   'Trinity Rescue Kit'),
            ('kaspersky',        'http://support.kaspersky.com'),
            ('alt-linux',        'ALT Linux'),
            ('Windows',          'Sergei Strelec'),
            ('ReactOS',          'ReactOS'),
            ('fsecure',          'fsecure'),
            ('pc-unlocker',      'default rwp'),
            ('pc-tool',          '/system/stage1'),
            ('grub2only',        'vba32rescue'),
            ('rising-av',        'BOOT_IMAGE=rising'),
            ('Avira-RS',         'Avira Rescue System'),
            ('insert',           'BOOT_IMAGE=insert'),
            ]

        for expected_distro, input_texts in test_inputs:
            for input_text in input_texts.lower().split('|'):
                distro = self.distro(False, [], input_text)
                assert distro==expected_distro, (
                    "From \"%s\", '%s' is expected but got '%s'" %
                    (input_text, expected_distro, distro))


    def test_distro_detection(self):
        def os_path_exists(f):
            if f.endswith('multibootusb.log'):
                return False
            return True
        os_path_exists_mock = MM()
        log_mock = MM()
        @patch('os.path.exists', os_path_exists)
        @patch('scripts.distro.log', log_mock)
        def _():
            fn = distro.detect_iso_from_file_list
            assert fn(['BOOT.wim', 'Sources']) == 'Windows'
            assert fn(['BOOT.wim', 'Sause']) is None
            assert fn(['config.isoclient', 'foo']) == 'opensuse'
            assert fn(['bar', 'dban', 'foo']) == 'slitaz'
            assert fn(['memtest.img']) == 'memtest'
            assert fn(['mt86.png','isolinux']) == 'raw_iso'
            assert fn(['menu.lst']) == 'grub4dos'
            assert fn(['bootwiz.cfg', 'bootmenu_logo.png']) == \
                'grub4dos_iso'
        _()
    
class ModernDistroDetection(unittest.TestCase):
    """Detection of current images that no longer carry legacy cfg hints."""

    def detect(self, file_list, input_text='', isobin_exists=False):
        with patch('scripts.iso.isolinux_bin_exist',
                   MM(return_value=isobin_exists)), \
             patch('os.walk', MM(return_value=[('/', [], ['grub.cfg'])])), \
             patch('scripts._7zip.list_iso', MM(return_value=file_list)), \
             patch('builtins.open', mock_open(read_data=input_text)):
            return distro.distro('{iso-cfg-dir}', 'image.iso')

    def test_ubuntu_2004_by_file_list(self):
        files = ['boot/grub/grub.cfg', 'boot/grub/loopback.cfg',
                 'casper/vmlinuz', 'casper/initrd',
                 'casper/filesystem.squashfs', '.disk/info',
                 'EFI/boot/bootx64.efi']
        self.assertEqual(self.detect(files), 'ubuntu')

    def test_ubuntu_1810_by_file_list(self):
        # #435: Ubuntu 18.10 cosmic has casper/vmlinuz but a legacy isolinux
        # layout; it must be detected as ubuntu instead of memdisk_iso.
        files = ['isolinux/isolinux.bin', 'isolinux/txt.cfg',
                 'casper/vmlinuz', 'casper/initrd.lz',
                 'casper/filesystem.squashfs', 'boot/grub/grub.cfg',
                 'EFI/boot/bootx64.efi']
        self.assertEqual(self.detect(files), 'ubuntu')
        self.assertNotEqual(self.detect(files), 'memdisk_iso')

    def test_ubuntu_1810_by_boot_casper_keyword(self):
        # Legacy Ubuntu 18.10 configs still pass boot=casper.
        text = ('append  file=/cdrom/preseed/ubuntu.seed boot=casper'
                ' initrd=/casper/initrd.lz quiet splash ---')
        self.assertEqual(self.detect([], text), 'ubuntu')

    def test_ubuntu_2404_by_file_list(self):
        files = ['.disk/casper-uuid-generic', 'boot/grub/grub.cfg',
                 'boot/grub/loopback.cfg', 'casper/vmlinuz', 'casper/initrd',
                 'casper/install-sources.yaml']
        text = ('linux /casper/vmlinuz file=/cdrom/preseed/ubuntu.seed'
                ' maybe-ubiquity quiet splash ---')
        self.assertEqual(self.detect(files, text), 'ubuntu')

    def test_arch_modern_by_file_list(self):
        files = ['arch/boot/x86_64/vmlinuz-linux',
                 'arch/boot/x86_64/initramfs-linux.img']
        self.assertEqual(self.detect(files), 'arch')

    def test_arch_modern_by_cfg_keyword(self):
        text = ('linux /arch/boot/x86_64/vmlinuz-linux'
                ' archisosearchuuid=2024-10-01-10-11-12 rw')
        self.assertEqual(self.detect([], text), 'arch')

    def test_debian_12_live(self):
        text = ('append initrd=/live/initrd.img boot=live components'
                ' quiet splash ---')
        files = ['isolinux/isolinux.bin', 'live/vmlinuz', 'live/initrd.img']
        self.assertEqual(self.detect(files, text, isobin_exists=True),
                         'debian')



class StrictDetectionTests(unittest.TestCase):
    """perform_strict_detections inspects files in the cfg staging dir."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, relpath, content):
        path = os.path.join(self.tmp.name, *relpath.split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(content)

    def test_wifislax_menu_is_detected(self):
        self.write('boot/syslinux/menu/vesamenu.cfg',
                   b'MENU LABEL Wifislax64 Live\n')
        self.assertEqual(
            distro.perform_strict_detections(self.tmp.name, []), 'wifislax')

    def test_salix_main_menu_is_detected(self):
        self.write('boot/menus/mainmenu.cfg', b'MENU LABEL SALIX LIVE\n')
        self.assertEqual(
            distro.perform_strict_detections(self.tmp.name, []), 'salix-live')

    def test_grml_vesamenu_is_detected_case_insensitively(self):
        self.write('boot/isolinux/vesamenu.cfg',
                   b'MENU TITLE  Grml - Live Linux\n')
        self.assertEqual(
            distro.perform_strict_detections(self.tmp.name, []), 'grml')

    def test_grml_forensic_vesamenu_is_detected(self):
        self.write('boot/isolinux/vesamenu.cfg',
                   b'menu title  Grml Forensic - Live Linux\n')
        self.assertEqual(
            distro.perform_strict_detections(self.tmp.name, []), 'grml')

    def test_grml_versioned_title_is_detected(self):
        self.write('boot/isolinux/vesamenu.cfg',
                   b'menu title  Grml 2017.09 Forensic - Live Linux\n')
        self.assertEqual(
            distro.perform_strict_detections(self.tmp.name, []), 'grml')

    def test_grml_forensic_iso_is_not_detected_as_slitaz(self):
        self.write('boot/isolinux/vesamenu.cfg',
                   b'menu title  Grml Forensic - Live Linux\n')
        self.write('boot/isolinux/addon_25_gxpe.cfg',
                   b'kernel /boot/addons/ipxe.lkrn\n')
        with patch('scripts.iso.isolinux_bin_exist', MM(return_value=True)), \
                patch('scripts._7zip.list_iso', MM(return_value=[
                    'boot/isolinux/isolinux.bin',
                    'boot/isolinux/vesamenu.cfg',
                    'boot/addons/ipxe.lkrn'])):
            self.assertEqual(
                distro.distro(self.tmp.name,
                              'grml64-forensic_2017.09-1.iso'), 'grml')

    def test_missing_files_return_none(self):
        self.assertIsNone(
            distro.perform_strict_detections(self.tmp.name, []))

    def test_strict_detection_takes_precedence_over_file_list(self):
        self.write('boot/syslinux/menu/vesamenu.cfg',
                   b'MENU LABEL Wifislax64 Live\n')
        with patch('scripts.iso.isolinux_bin_exist', MM(return_value=False)), \
             patch('scripts._7zip.list_iso',
                   MM(return_value=['casper/vmlinuz', 'boot/grub/grub.cfg'])):
            self.assertEqual(
                distro.distro(self.tmp.name, 'image.iso'), 'wifislax')


class CfgScanningTests(unittest.TestCase):
    """Walk a real temp cfg dir; only ISO probing is mocked."""

    def detect(self, files, iso_link='image.iso', file_list=None):
        with tempfile.TemporaryDirectory() as tmp:
            for name, content in files:
                with open(os.path.join(tmp, name), 'w',
                          encoding='utf-8') as f:
                    f.write(content)
            with patch('scripts.iso.isolinux_bin_exist',
                       MM(return_value=False)), \
                 patch('scripts._7zip.list_iso',
                       MM(return_value=file_list or [])):
                return distro.distro(tmp, iso_link)

    def test_i18n_cfg_is_skipped_for_salix(self):
        # '(acentos)' contains 'centos'; i18n.cfg must not trigger centos.
        self.assertEqual(
            self.detect([('i18n.cfg',
                          'MENU LABEL English US (acentos)\n')]),
            'memdisk_iso')

    def test_non_cfg_files_are_ignored(self):
        self.assertEqual(
            self.detect([('README.md', 'boot=casper')]), 'memdisk_iso')

    def test_txt_and_lst_files_are_scanned(self):
        self.assertEqual(
            self.detect([('readme.txt', 'BOOT=CASPER\n')]), 'ubuntu')
        self.assertEqual(
            self.detect([('menu.lst',
                          'linux /arch/boot/x86_64/vmlinuz-linux'
                          ' ARCHISOSEARCHUUID=2024-10-01\n')]),
            'arch')

    def test_fedora_label_root(self):
        self.assertEqual(
            self.detect([('grub.cfg',
                          'append root=live:LABEL=Fedora-41 rd.live.image'
                          ' quiet\n')]),
            'fedora')

    def test_opensuse_live_is_not_detected_as_fedora(self):
        # #421: openSUSE live images (kiwi-live) also start the kernel with
        # root=live:CDLABEL=, but their initrd only understands CDLABEL and
        # dies on the root=live:UUID=... FedoraConfigTweaker would write.
        text = ('label openSUSE Leap 15.0 KDE Live\n'
                '    kernel linux\n'
                '    append initrd=initrd splash=silent quiet'
                ' root=live:CDLABEL=openSUSE_Leap_15.0_KDE_Live'
                ' rd.live.image rd.live.overlay.persistent showopts\n')
        files = ['boot/x86_64/loader/isolinux.bin',
                 'boot/x86_64/loader/linux',
                 'boot/x86_64/loader/initrd',
                 'LiveOS/squashfs.img',
                 'EFI/BOOT/grub.cfg']
        self.assertEqual(
            self.detect([('isolinux.cfg', text)], file_list=files),
            'opensuse-live')

    def test_opensuse_install_and_fedora_detection_still_work(self):
        self.assertEqual(
            self.detect([('grub.cfg',
                          'menuentry "Installation" --class opensuse {\n')]),
            'opensuse-install')
        self.assertEqual(
            self.detect([('grub.cfg',
                          'append root=live:CDLABEL=Fedora-WS-Live-41'
                          ' rd.live.image quiet\n')]),
            'fedora')

    def test_img_extension_is_memdisk_img(self):
        self.assertEqual(self.detect([], iso_link='floppy.img'),
                         'memdisk_img')

    def test_unknown_extension_without_match_returns_none(self):
        self.assertIsNone(self.detect([], iso_link='archive.bin'))

    def test_file_list_detection_is_case_insensitive(self):
        self.assertEqual(
            distro.detect_iso_from_file_list(['CasPer/VmlinuZ']), 'ubuntu')
        self.assertEqual(
            distro.detect_iso_from_file_list(
                ['ARCH/Boot/x86_64/VMlinuz-linux']), 'arch')
        self.assertIsNone(distro.detect_iso_from_file_list(['random.bin']))
class KeywordMisdetectionTests(unittest.TestCase):
    """Regression tests for upstream issues #420 and #401."""

    def detect(self, files, isobin=False):
        with tempfile.TemporaryDirectory() as tmp:
            for rel, content in files:
                path = os.path.join(tmp, *rel.split('/'))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
            with patch('scripts.iso.isolinux_bin_exist',
                       MM(return_value=isobin)), \
                 patch('scripts._7zip.list_iso', MM(return_value=[])):
                return distro.distro(tmp, 'image.iso')

    def test_ping_keyword_no_longer_matches_slitaz(self):
        # #420: 'PING' matched any text containing 'keeping'/'shopping'.
        for text in ('Please keep keeping your files', 'PING'):
            self.assertEqual(
                self.detect([('readme.txt', text + '\n')]),
                'memdisk_iso')

    def test_reactos_not_detected_as_slitaz(self):
        self.assertEqual(
            self.detect([('README.txt', 'keeping notes\n'),
                         ('grub.cfg', 'module /ReactOS\n')]),
            'ReactOS')

    def test_super_grub_disk_still_detected_alone(self):
        self.assertEqual(
            self.detect([('grub.cfg', 'set title=Super Grub Disk\n')]),
            'sgrubd2')

    def test_super_grub_disk_does_not_shadow_partedmagic(self):
        # #401: PartedMagic ISOs mention Super Grub Disk in one file and
        # must still be reported as parted-magic, regardless of file order.
        for order in ((0, 1), (1, 0)):
            files = [
                ('a/menu.cfg', 'Super Grub Disk\n'),
                ('b/isolinux.cfg', 'append pmagic\n'),
            ]
            self.assertEqual(
                self.detect([files[i] for i in order], isobin=True),
                'parted-magic')

    def test_partial_slitaz_keywords_still_work(self):
        for kw in ('slitaz', 'lkrn', 'tinycore', 'OSForensics'):
            self.assertEqual(
                self.detect([('isolinux.cfg', kw + '\n')]), 'slitaz')

class KeywordScanOrderTests(unittest.TestCase):
    """Regression tests for upstream issue #503."""

    def detect(self, order, files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, content in files:
                with open(os.path.join(tmp, name), 'w',
                          encoding='utf-8') as f:
                    f.write(content)
            walk_result = [(tmp, [], [files[i][0] for i in order])]
            with patch('scripts.iso.isolinux_bin_exist',
                       MM(return_value=True)), \
                 patch('scripts._7zip.list_iso',
                       MM(return_value=['isolinux/isolinux.bin'])), \
                 patch('os.walk', MM(return_value=walk_result)):
                return distro.distro(tmp, 'clonezilla-live.iso')

    def test_boot_live_not_shadowed_by_redhat_mention(self):
        # #503: Clonezilla/GParted cfg files mention Red Hat in one file
        # while syslinux.cfg carries 'boot=live'. Detection must not depend
        # on the os.walk() order of the extracted cfg files.
        files = [
            ('readme.txt', 'Based on redhat and Debian\n'),
            ('syslinux.cfg',
             'append initrd=/live/initrd.img boot=live union=overlay\n'),
        ]
        for order in ((0, 1), (1, 0)):
            self.assertEqual(self.detect(order, files), 'debian')

    def test_redhat_only_file_is_still_redhat(self):
        files = [('isolinux.cfg', 'KERNEL vmlinuz\nMENU redhat\n')]
        self.assertEqual(self.detect((0,), files), 'redhat')

if __name__ == '__main__':
    unittest.main()
