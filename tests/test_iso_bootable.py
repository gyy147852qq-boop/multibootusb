import os
import shutil
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import iso
from scripts.isodump3 import ISO9660


SECTOR = 2048
PVD_SECTOR = 16
BOOT_RECORD_SECTOR = 17
TERMINATOR_SECTOR = 18
ROOT_DIR_SECTOR = 19
CATALOG_SECTOR = 20
TOTAL_SECTORS = 32


def _root_dir_record(extent, length):
    rec = bytearray(34)
    rec[0] = 34
    rec[1] = 0
    struct.pack_into('<L', rec, 2, extent)
    struct.pack_into('>L', rec, 6, extent)
    struct.pack_into('<L', rec, 10, length)
    struct.pack_into('>L', rec, 14, length)
    rec[25] = 0x02  # directory
    struct.pack_into('<H', rec, 28, 1)
    struct.pack_into('>H', rec, 30, 1)
    rec[32] = 1
    rec[33] = 0  # "."
    return bytes(rec)


def _pvd(total_sectors=TOTAL_SECTORS):
    pvd = bytearray(SECTOR)
    pvd[0] = 1
    pvd[1:6] = b'CD001'
    pvd[6] = 1
    pvd[8:40] = b'LINUX'.ljust(32, b' ')
    pvd[40:72] = b'SYNTHETIC'.ljust(32, b' ')
    struct.pack_into('<L', pvd, 80, total_sectors)
    struct.pack_into('>L', pvd, 84, total_sectors)
    struct.pack_into('<H', pvd, 128, SECTOR)
    struct.pack_into('>H', pvd, 130, SECTOR)
    pvd[156:190] = _root_dir_record(ROOT_DIR_SECTOR, SECTOR)
    pvd[881] = 1
    return bytes(pvd)


def _boot_record(catalog_lba, system_id=b'EL TORITO SPECIFICATION'):
    bvd = bytearray(SECTOR)
    bvd[0] = 0
    bvd[1:6] = b'CD001'
    bvd[6] = 1
    bvd[7:7 + len(system_id)] = system_id
    struct.pack_into('<L', bvd, 71, catalog_lba)
    return bytes(bvd)


def _terminator():
    vd = bytearray(SECTOR)
    vd[0] = 0xFF
    vd[1:6] = b'CD001'
    vd[6] = 1
    return bytes(vd)


def _root_dir():
    block = bytearray(SECTOR)
    block[0:34] = _root_dir_record(ROOT_DIR_SECTOR, SECTOR)
    return bytes(block)


def _validation_entry(header=0x01):
    entry = bytearray(32)
    entry[0] = header
    entry[1] = 0x00
    entry[4:28] = b'MultiBootUSB'.ljust(24, b'\x00')
    entry[30] = 0x55
    entry[31] = 0xAA
    checksum = (-sum(struct.unpack('<16H', bytes(entry)))) & 0xFFFF
    struct.pack_into('<H', entry, 28, checksum)
    return bytes(entry)


def _catalog_entry(first_byte, load_rba=21):
    entry = bytearray(32)
    entry[0] = first_byte
    entry[1] = 0x00  # no emulation
    struct.pack_into('<H', entry, 6, 1)  # sector count
    struct.pack_into('<L', entry, 8, load_rba)
    return bytes(entry)


def build_iso(path, mbr=False, boot_record=True, catalog_lba=CATALOG_SECTOR,
              catalog_entries=(0x88,), validation_header=0x01,
              corrupt_checksum=False, boot_system_id=b'EL TORITO SPECIFICATION',
              total_sectors=TOTAL_SECTORS):
    """Build a minimal synthetic ISO9660 image with an optional El Torito catalog."""
    image = bytearray(SECTOR * total_sectors)
    if mbr:
        image[0x01FE:0x0200] = b'\x55\xAA'
    image[PVD_SECTOR * SECTOR:(PVD_SECTOR + 1) * SECTOR] = _pvd(total_sectors)
    image[TERMINATOR_SECTOR * SECTOR:(TERMINATOR_SECTOR + 1) * SECTOR] = _terminator()
    image[ROOT_DIR_SECTOR * SECTOR:(ROOT_DIR_SECTOR + 1) * SECTOR] = _root_dir()
    if boot_record:
        image[BOOT_RECORD_SECTOR * SECTOR:(BOOT_RECORD_SECTOR + 1) * SECTOR] = \
            _boot_record(catalog_lba, boot_system_id)

    catalog = bytearray(_validation_entry(header=validation_header))
    if corrupt_checksum:
        catalog[28] ^= 0xFF
    for first_byte in catalog_entries:
        catalog += _catalog_entry(first_byte)
    if len(catalog) < 64:
        catalog += b'\x00' * (64 - len(catalog))
    start = CATALOG_SECTOR * SECTOR
    image[start:start + len(catalog)] = catalog

    with open(path, 'wb') as f:
        f.write(image)
    return path


class IsoBootableTests(unittest.TestCase):
    """#113: El Torito-only bootable images must be detected."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix='mbusb-iso-bootable-')
        self.addCleanup(shutil.rmtree, self.tmpdir, True)

    def _iso_path(self, name='synthetic.iso', **kwargs):
        return build_iso(os.path.join(self.tmpdir, name), **kwargs)

    def _check(self, path):
        fs = ISO9660(path)
        try:
            return fs.checkISOBootable()
        finally:
            fs.isoFile.close()

    def test_mbr_signature_is_bootable(self):
        self.assertTrue(self._check(self._iso_path(mbr=True)))

    def test_mbr_signature_without_el_torito_is_bootable(self):
        self.assertTrue(self._check(self._iso_path(mbr=True, boot_record=False)))

    def test_el_torito_bootable_entry_without_mbr(self):
        # DSLinux-like: no 0x55AA at 0x01FE, only an El Torito boot catalog.
        self.assertTrue(self._check(self._iso_path(mbr=False, catalog_entries=(0x88,))))

    def test_el_torito_bootable_entry_after_non_bootable_entry(self):
        path = self._iso_path(catalog_entries=(0x00, 0x88))
        self.assertTrue(self._check(path))

    def test_el_torito_bootable_entry_after_section_header(self):
        path = self._iso_path(catalog_entries=(0x90, 0x88))
        self.assertTrue(self._check(path))

    def test_el_torito_non_bootable_entry_is_false(self):
        path = self._iso_path(catalog_entries=(0x00,))
        self.assertFalse(self._check(path))

    def test_el_torito_empty_catalog_is_false(self):
        path = self._iso_path(catalog_entries=())
        self.assertFalse(self._check(path))

    def test_bad_checksum_is_false(self):
        path = self._iso_path(corrupt_checksum=True)
        self.assertFalse(self._check(path))

    def test_bad_validation_header_is_false(self):
        path = self._iso_path(validation_header=0x02)
        self.assertFalse(self._check(path))

    def test_catalog_lba_out_of_range_is_false(self):
        path = self._iso_path(catalog_lba=5000)
        self.assertFalse(self._check(path))

    def test_non_el_torito_boot_record_is_not_bootable(self):
        path = self._iso_path(boot_system_id=b'SOMETHING ELSE')
        self.assertFalse(self._check(path))

    def test_plain_iso_is_false(self):
        self.assertFalse(self._check(self._iso_path(boot_record=False)))

    def test_iso_is_bootable_public_api(self):
        path = self._iso_path(mbr=False, catalog_entries=(0x88,))
        self.assertTrue(iso.is_bootable(path))
        plain = self._iso_path('plain.iso', boot_record=False)
        self.assertFalse(iso.is_bootable(plain))


if __name__ == '__main__':
    unittest.main()