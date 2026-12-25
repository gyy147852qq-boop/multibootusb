import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from unittest.mock import MagicMock, patch

from scripts.update_cfg_file import puppy_boot_params, rewrite_puppy_cfg


PUPPY64_ISO = 'xenialpup64-7.5-uefi.iso'
PUPPY64_BASE = 'xenialpup64-7.5-uefi'
PARAMS = 'pmedia=usbflash psubok=TRUE psubdir=/multibootusb/%s/' % (
    PUPPY64_BASE)

# Kernel lines of the real xenialpup 7.5 UEFI grub.cfg (issue #389): the
# "No KMS" entry has no pmedia= parameter at all.
GRUB_CFG = (
    'insmod png\n'
    'background_image /xenial.png\n'
    'set timeout=10\n'
    'menuentry "Start xenialpup64" {\n'
    '\tlinux /vmlinuz pfix=fsck pmedia=cd\n'
    '\tinitrd /initrd.gz\n'
    '}\n'
    'menuentry "Start xenialpup64 - RAM only" {\n'
    '\tlinux /vmlinuz pfix=ram pmedia=cd\n'
    '\tinitrd /initrd.gz\n'
    '}\n'
    'menuentry "Start xenialpup64 - No X" {\n'
    '\tlinux /vmlinuz pfix=nox pmedia=cd\n'
    '\tinitrd /initrd.gz\n'
    '}\n'
    'menuentry "Start xenialpup64 - No KMS" {\n'
    '\tlinux /vmlinuz nomodeset\n'
    '\tinitrd /initrd.gz\n'
    '}\n'
    'menuentry "Shutdown" {\n'
    '\thalt\n'
    '}\n'
    'menuentry "Reboot" {\n'
    '\treboot\n'
    '}\n'
)

ISOLINUX_CFG = (
    'default xenialpup64\n'
    'prompt 1\n'
    'ui vesamenu.c32\n'
    'menu background xenial.png\n'
    'label xenialpup64\n'
    '    menu label Xenialpup64 7.5\n'
    '    linux vmlinuz\n'
    '    initrd initrd.gz\n'
    '    append pfix=fsck pmedia=cd\n'
    'label xenialpup64-fsck\n'
    '    menu label Xenialpup64 7.5 - Check filesystem\n'
    '    linux vmlinuz\n'
    '    initrd initrd.gz\n'
    '    append pfix=fsck pmedia=cd\n'
    'label xenialpup64-ram\n'
    '    menu label Xenialpup64 7.5 - RAM only\n'
    '    linux vmlinuz\n'
    '    initrd initrd.gz\n'
    '    append pfix=ram pmedia=cd\n'
)


def kernel_lines(text, prefix):
    return [l for l in text.splitlines()
            if l.lstrip().lower().startswith(prefix)]


class PuppyBootParamsTests(unittest.TestCase):

    def test_params_point_to_the_extracted_iso_directory(self):
        self.assertEqual(
            puppy_boot_params(PUPPY64_BASE),
            'pmedia=usbflash psubok=TRUE psubdir=/multibootusb/%s/'
            % PUPPY64_BASE)


class PuppyCfgRewriteTests(unittest.TestCase):

    def test_every_grub_kernel_line_gets_usb_params(self):
        out = rewrite_puppy_cfg(GRUB_CFG, PUPPY64_BASE)
        linux_lines = kernel_lines(out, 'linux')
        self.assertEqual(len(linux_lines), 4)
        for line in linux_lines:
            self.assertIn(PARAMS, line)
            self.assertNotIn('pmedia=cd', line)
        self.assertIn('nomodeset ' + PARAMS, out)
        # non-kernel lines are left alone
        for line in ('\tinitrd /initrd.gz', 'menuentry "Shutdown" {',
                     '\thalt', 'background_image /xenial.png'):
            self.assertIn(line, out.splitlines())

    def test_every_isolinux_append_line_is_rewritten(self):
        out = rewrite_puppy_cfg(ISOLINUX_CFG, PUPPY64_BASE)
        append_lines = kernel_lines(out, 'append')
        self.assertEqual(len(append_lines), 3)
        for line in append_lines:
            self.assertIn(PARAMS, line)
            self.assertNotIn('pmedia=cd', line)
        # A bare 'linux vmlinuz' line takes its parameters from 'append'.
        for line in kernel_lines(out, 'linux'):
            self.assertEqual(line.strip(), 'linux vmlinuz')
        self.assertIn('    initrd initrd.gz\n', out)

    def test_bare_grub_kernel_line_without_params_gets_params(self):
        out = rewrite_puppy_cfg('menuentry "x" {\n\tlinux /vmlinuz\n}\n',
                                PUPPY64_BASE)
        self.assertIn('\tlinux /vmlinuz ' + PARAMS + '\n', out)

    def test_loopback_kernel_path_is_treated_as_grub_line(self):
        out = rewrite_puppy_cfg('\tlinux (loop)/vmlinuz nomodeset\n',
                                PUPPY64_BASE)
        self.assertEqual(out, '\tlinux (loop)/vmlinuz nomodeset %s\n'
                         % PARAMS)

    def test_existing_pmedia_is_not_overwritten(self):
        content = ('\tlinux /vmlinuz pmedia=usbflash psubdir=/other/\n'
                   '    append pmedia=usbhd\n')
        self.assertEqual(rewrite_puppy_cfg(content, PUPPY64_BASE), content)

    def test_rootfstype_line_gets_params_before_rootfstype(self):
        out = rewrite_puppy_cfg('    append rootfstype=auto quiet\n',
                                PUPPY64_BASE)
        tokens = out.split()
        self.assertEqual(tokens[1:4], PARAMS.split())
        self.assertEqual(tokens[4], 'rootfstype=auto')
        self.assertEqual(tokens[5], 'quiet')

    def test_carriage_returns_are_preserved(self):
        content = ('label x\r\n'
                   '    linux vmlinuz\r\n'
                   '    append nomodeset\r\n')
        out = rewrite_puppy_cfg(content, PUPPY64_BASE)
        self.assertIn('    append nomodeset ' + PARAMS + '\r\n', out)
        self.assertNotIn('\r\r', out)
        self.assertEqual(out.replace(PARAMS, ''), content.replace(
            'append nomodeset', 'append nomodeset '))

    def test_linux16_comments_and_non_kernel_lines_untouched(self):
        content = ('# linux /vmlinuz nomodeset\n'
                   'linux16 /isolinux/memtest\n'
                   'com32 vesamenu.c32\n'
                   'set timeout=10\n')
        self.assertEqual(rewrite_puppy_cfg(content, PUPPY64_BASE), content)


class PuppyCfgPipelineTests(unittest.TestCase):
    """#389: update_distro_cfg_files rewrites a Puppy 7.5 UEFI tree."""

    def test_puppy_uefi_tree_grub_and_syslinux_cfg_are_rewritten(self):
        from scripts import config, update_cfg_file
        with tempfile.TemporaryDirectory() as mount:
            install_dir = os.path.join(mount, 'multibootusb', PUPPY64_BASE)
            os.makedirs(install_dir)
            grub_cfg = os.path.join(install_dir, 'grub.cfg')
            isolinux_cfg = os.path.join(install_dir, 'isolinux.cfg')
            for path, text in ((grub_cfg, GRUB_CFG),
                               (isolinux_cfg, ISOLINUX_CFG)):
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(text)
            for name in ('vmlinuz', 'initrd.gz'):
                with open(os.path.join(install_dir, name), 'wb') as f:
                    f.write(b'\x00')
            efi_dir = os.path.join(mount, 'EFI', 'BOOT')
            os.makedirs(efi_dir)
            # Recognised by gen.grub_efi_exist() so no EFI binary is copied.
            with open(os.path.join(efi_dir, 'bootx64.efi'), 'wb') as f:
                f.write(b'multibootusb\x00')
            iso_link = os.path.join(mount, PUPPY64_ISO)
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
                        iso_link, 'L:', 'puppy')
            finally:
                config.usb_mount, config.image_path = saved
            with open(grub_cfg, encoding='utf-8') as f:
                grub_out = f.read()
            syslinux_cfg = os.path.join(install_dir, 'syslinux.cfg')
            with open(syslinux_cfg, encoding='utf-8') as f:
                syslinux_out = f.read()
        self.assertIn('/multibootusb/%s/vmlinuz nomodeset %s'
                      % (PUPPY64_BASE, PARAMS), grub_out)
        self.assertIn('/multibootusb/%s/initrd.gz' % PUPPY64_BASE, grub_out)
        self.assertNotIn('pmedia=cd', grub_out)
        for line in kernel_lines(grub_out, 'linux'):
            self.assertIn(PARAMS, line)
        self.assertNotIn('pmedia=cd', syslinux_out)
        for line in kernel_lines(syslinux_out, 'append'):
            self.assertIn(PARAMS, line)
        self.assertEqual(len(kernel_lines(syslinux_out, 'append')), 3)


if __name__ == '__main__':
    unittest.main()