import lzma
import os
import struct
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE_IMG = os.path.join(REPO_ROOT, 'data', 'multibootusb', 'grub', 'core.img')

LZMA_FILTERS = [{
    'id': lzma.FILTER_LZMA1,
    'dict_size': 1 << 16,
    'lc': 3,
    'lp': 0,
    'pb': 2,
}]

OBJ_TYPE_ELF = 0
OBJ_TYPE_PREFIX = 3


def decompress_core(data):
    """Return the uncompressed GRUB core payload and its header fields."""
    compressed_size, uncompressed_size = struct.unpack_from('<II', data, 512 + 8)
    compressed_start = len(data) - compressed_size
    if compressed_start <= 512:
        raise AssertionError('invalid compressed size in GRUB core image')
    decompressor = lzma.LZMADecompressor(
        format=lzma.FORMAT_RAW, filters=LZMA_FILTERS)
    payload = decompressor.decompress(data[compressed_start:])
    if len(payload) != uncompressed_size:
        raise AssertionError(
            'decompressed payload size %d does not match header %d'
            % (len(payload), uncompressed_size))
    return payload


def elf_section_data(body):
    """Return {section name: bytes} for a 32-bit little-endian GRUB module."""
    if not body.startswith(b'\x7fELF') or body[4] != 1 or body[5] != 1:
        raise AssertionError('embedded object is not an ELF32 module')
    shoff = struct.unpack_from('<I', body, 0x20)[0]
    shentsize, shnum, shstrndx = struct.unpack_from('<HHH', body, 0x2e)
    shstr_hdr = shoff + shstrndx * shentsize
    shstr_off = struct.unpack_from('<I', body, shstr_hdr + 0x10)[0]
    sections = {}
    for index in range(shnum):
        header = shoff + index * shentsize
        sh_name = struct.unpack_from('<I', body, header)[0]
        sh_offset, sh_size = struct.unpack_from('<II', body, header + 0x10)
        name_end = body.find(b'\0', shstr_off + sh_name)
        name = body[shstr_off + sh_name:name_end].decode('ascii', 'replace')
        sections[name] = body[sh_offset:sh_offset + sh_size]
    return sections


def parse_modules(payload):
    """Return (elf modules, prefix) stored in the GRUB core module section."""
    magic = None
    search_from = 0
    while True:
        index = payload.find(b'mimg', search_from)
        if index < 0:
            break
        offset, total = struct.unpack_from('<II', payload, index + 4)
        if offset == 12 and index + total == len(payload):
            magic = index
            break
        search_from = index + 1
    if magic is None:
        raise AssertionError('GRUB module info header not found in core image')
    _, total = struct.unpack_from('<II', payload, magic + 4)
    pos = magic + 12
    end = magic + total
    modules = []
    prefix = None
    while pos < end:
        obj_type, obj_size = struct.unpack_from('<II', payload, pos)
        body = payload[pos + 8:pos + obj_size]
        if obj_type == OBJ_TYPE_ELF:
            sections = elf_section_data(body)
            name = sections.get('.modname', b'').split(b'\0')[0].decode('ascii')
            deps = [dep.decode('ascii') for dep in
                    sections.get('.moddeps', b'').split(b'\0') if dep]
            modules.append({'name': name, 'deps': deps})
        elif obj_type == OBJ_TYPE_PREFIX:
            prefix = body.split(b'\0')[0].decode('utf-8')
        pos += (obj_size + 3) & ~3
    if pos != end:
        raise AssertionError('GRUB module section is not aligned to its size')
    return modules, prefix


class BundledGrubCoreImageTests(unittest.TestCase):
    """#555: BIOS GRUB2 must be able to read an ext2/3/4 USB partition."""

    @classmethod
    def setUpClass(cls):
        with open(CORE_IMG, 'rb') as f:
            cls.payload = decompress_core(f.read())
        cls.modules, cls.prefix = parse_modules(cls.payload)
        cls.module_names = {module['name'] for module in cls.modules}

    def test_core_embeds_ext2_filesystem_module(self):
        # grub.cfg already runs "insmod ext2", but GRUB has to read the
        # ext2/ext4 partition first to find grub.cfg. Without ext2 in core.img
        # the "Load GRUB2 BootManager" entry drops to "unknown filesystem" /
        # grub rescue on an ext4 USB disk (#555).
        self.assertIn('ext2', self.module_names)

    def test_core_keeps_existing_filesystem_and_disk_modules(self):
        for name in ('biosdisk', 'part_msdos', 'part_gpt', 'fshelp',
                     'fat', 'ntfs', 'exfat'):
            with self.subTest(name=name):
                self.assertIn(name, self.module_names)

    def test_all_core_module_dependencies_are_embedded(self):
        for module in self.modules:
            for dep in module['deps']:
                with self.subTest(module=module['name'], dependency=dep):
                    self.assertIn(dep, self.module_names)

    def test_core_prefix_is_multibootusb_grub(self):
        self.assertEqual(self.prefix, '/multibootusb/grub')


if __name__ == '__main__':
    unittest.main()