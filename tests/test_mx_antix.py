import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import distro as distro_mod
from scripts.update_cfg_file import AntixConfigTweaker, ConfigTweakerParam


ISO_NAME = 'MX-19.2_x64.iso'
DISTRO_PATH = '/multibootusb/' + ISO_NAME[:-4]

# boot/isolinux/isolinux.cfg from the MX Linux 19 era iso template
# (MX-Linux/mx-iso-template, 2020): the kernel lives under /antiX/, which is
# what the keyword rule matches for MX.
MX_19_ISOLINUX_CFG = (
    'DEFAULT vesamenu.c32\n'
    'MENU TITLE Welcome to %FULL_DISTRO_NAME% (%CODE_NAME%)\n'
    'LABEL live\n'
    '    MENU LABEL  %FULL_DISTRO_NAME% (%RELEASE_DATE%)\n'
    '    KERNEL /antiX/vmlinuz\n'
    '    INITRD /antiX/initrd.gz\n'
    'LABEL checkmedia\n'
    '    KERNEL /antiX/vmlinuz\n'
    '    INITRD /antiX/initrd.gz\n'
)


class Mx19DistroDetectionTests(unittest.TestCase):
    """#531: MX 19 ISOs must still reach the antix config tweaker."""

    def test_mx19_template_is_detected_as_antix(self):
        with tempfile.TemporaryDirectory() as staging:
            isolinux_dir = os.path.join(staging, 'boot', 'isolinux')
            os.makedirs(isolinux_dir)
            with open(os.path.join(isolinux_dir, 'isolinux.cfg'), 'w') as f:
                f.write(MX_19_ISOLINUX_CFG)
            with mock.patch('scripts.iso.isolinux_bin_exist',
                            return_value=True), \
                    mock.patch('scripts._7zip.list_iso',
                               return_value=['boot/isolinux/isolinux.cfg',
                                             'antiX/vmlinuz',
                                             'antiX/initrd.gz']):
                detected = distro_mod.distro(staging, ISO_NAME)
        self.assertEqual(detected, 'antix')


class Mx19AntixConfigTweakerTests(unittest.TestCase):

    def _tweak(self, files):
        with tempfile.TemporaryDirectory() as mount:
            distro_dir = os.path.join(mount, 'multibootusb', ISO_NAME[:-4])
            os.makedirs(distro_dir, exist_ok=True)
            for relpath, content in files.items():
                path = os.path.join(distro_dir, *relpath.split('/'))
                parent = os.path.dirname(path)
                if parent:
                    os.makedirs(parent, exist_ok=True)
                with open(path, 'w') as f:
                    f.write(content)
            params = ConfigTweakerParam(
                '/isos/' + ISO_NAME, DISTRO_PATH, 0, '1234-ABCD',
                mount, mount, 'vfat')
            return AntixConfigTweaker('antix', params).tweak(
                'append quiet\n')

    def assert_mx_boot_params(self, out):
        tokens = out.split()
        self.assertIn('buuid=1234-ABCD', tokens)
        self.assertIn('bdir=%s/antiX' % DISTRO_PATH, tokens)

    def test_mx19_version_file_gets_buuid_and_bdir(self):
        out = self._tweak({'version': 'MX-19.2_x64 Patito feo\n'})
        self.assert_mx_boot_params(out)

    def test_mx19_without_version_file_reads_isolinux_cfg(self):
        out = self._tweak({
            'boot/isolinux/isolinux.cfg':
                'MENU TITLE MX-19.2_x64 Patito feo\n'
                'KERNEL /antiX/vmlinuz\n',
        })
        self.assert_mx_boot_params(out)

    def test_mx19_without_version_or_cfg_uses_filename_match(self):
        out = self._tweak({'MX-19.2_x64_readme.txt': 'MX Linux 19.2\n'})
        self.assert_mx_boot_params(out)

    def test_mx16_keeps_legacy_image_dir(self):
        out = self._tweak({'version': 'MX-16.1_x64\n'})
        tokens = out.split()
        self.assertIn('image_dir=%s' % DISTRO_PATH, tokens)
        self.assertFalse(any(t.startswith('buuid=') for t in tokens))


if __name__ == '__main__':
    unittest.main()