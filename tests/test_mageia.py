import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch, mock_open

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import distro
from scripts import grub
from scripts import update_cfg_file


class MageiaDetectionTests(unittest.TestCase):
    """#241: upstream 67b3f6f - Mageia live images are their own distro."""

    def test_mgalive_keyword_detects_mageialive(self):
        with patch('scripts.iso.isolinux_bin_exist', MagicMock(return_value=True)), \
                patch('os.walk', MagicMock(return_value=[('/', [], ['grub.cfg'])])), \
                patch('scripts._7zip.list_iso', MagicMock(return_value=[])), \
                patch('builtins.open',
                      mock_open(read_data='append root=LABEL=MGALIVE_6 '
                                          'mgalive.basedir=/x')):
            self.assertEqual(distro.distro('{iso-cfg-dir}', 'mageia-6-live.iso'),
                             'mageialive')


class MageiaCfgRewriteTests(unittest.TestCase):
    """#241: mageialive entries use the USB UUID and mgalive.basedir."""

    def test_label_is_rewritten_to_uuid_and_basedir(self):
        iso_name = 'mageia-6-live.iso'
        with tempfile.TemporaryDirectory() as mount:
            loader_dir = os.path.join(mount, 'multibootusb', 'mageia-6-live',
                                      'isolinux')
            os.makedirs(loader_dir)
            cfg_path = os.path.join(loader_dir, 'isolinux.cfg')
            with open(cfg_path, 'w', encoding='utf-8') as f:
                f.write('label live\n'
                        '  append initrd=/isolinux/initrd.img '
                        'root=LABEL=MGALIVE_6 rd.live.image\n')
            efi_dir = os.path.join(mount, 'EFI', 'BOOT')
            os.makedirs(efi_dir)
            # Recognised by gen.grub_efi_exist() so no EFI binary is copied.
            with open(os.path.join(efi_dir, 'bootx64.efi'), 'wb') as f:
                f.write(b'multibootusb\x00')
            usb_details = {'uuid': 'ABCD-1234', 'label': 'USB',
                           'mount_point': mount, 'file_system': 'vfat'}
            iso_link = os.path.join(mount, iso_name)
            saved = (config.usb_mount, config.image_path)
            config.usb_mount = mount
            config.image_path = iso_link
            try:
                with patch.object(update_cfg_file, 'details',
                                  MagicMock(return_value=usb_details)), \
                        patch.object(update_cfg_file, 'update_mbusb_cfg_file'), \
                        patch.object(update_cfg_file.grub,
                                     'mbusb_update_grub_cfg'):
                    update_cfg_file.update_distro_cfg_files(
                        iso_link, 'G:', 'mageialive')
            finally:
                config.usb_mount, config.image_path = saved
            with open(cfg_path, encoding='utf-8') as f:
                text = f.read()
        self.assertIn('UUID=ABCD-1234', text)
        self.assertIn('mgalive.basedir=/multibootusb/mageia-6-live', text)
        self.assertNotIn('LABEL=', text)


class MageiaGrubCandidateTests(unittest.TestCase):
    """#241: Mageia live prefers the second GRUB candidate (67b3f6f)."""

    def _menu_entry(self, distro_name):
        with tempfile.TemporaryDirectory() as mount:
            grub_dir = os.path.join(mount, 'multibootusb', 'grub')
            os.makedirs(grub_dir)
            grub_cfg = os.path.join(grub_dir, 'grub.cfg')
            with open(grub_cfg, 'w', encoding='utf-8') as f:
                f.write('set timeout=5\n')
            with patch.object(config, 'usb_mount', mount), \
                    patch.object(config, 'image_path', 'mageia-6-live.iso'), \
                    patch.object(config, 'distro', distro_name), \
                    patch.object(grub.iso, 'isolinux_bin_dir',
                                 return_value=False), \
                    patch.object(grub.iso, 'get_file_list', side_effect=[
                        ['boot/grub/loopback.cfg'],
                        ['boot/grub/grub.cfg']]), \
                    patch.object(grub.iso, 'iso_size', return_value=0), \
                    patch.object(grub.gen, 'log'):
                grub.mbusb_update_grub_cfg()
            with open(grub_cfg, encoding='utf-8') as f:
                lines = [l for l in f.read().splitlines()
                         if 'configfile' in l]
        self.assertEqual(len(lines), 1)
        return lines[0]

    def test_mageialive_uses_second_candidate_grub_cfg(self):
        line = self._menu_entry('mageialive')
        self.assertIn('/multibootusb/mageia-6-live/boot/grub/grub.cfg', line)

    def test_other_distros_keep_first_candidate_loopback_cfg(self):
        line = self._menu_entry('ubuntu')
        self.assertIn('/multibootusb/mageia-6-live/boot/grub/loopback.cfg',
                      line)


if __name__ == '__main__':
    unittest.main()