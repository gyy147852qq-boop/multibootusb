import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location(
    'mbusb_build_windows', ROOT / 'packaging' / 'build_windows.py')
bw = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(bw)


class RunBuildRetryTests(unittest.TestCase):
    """packaging/build_windows.py retries flaky PyInstaller bundling."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dist = Path(self.tmp.name) / 'dist'
        self.work = Path(self.tmp.name) / 'work'
        patcher = patch.multiple(bw, DIST=self.dist, WORK=self.work)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_success_first_attempt(self):
        with patch.object(bw, 'build_once', return_value=None) as once:
            bw.run_build(clean=True, skip_smoke=False, attempts=2)
        self.assertEqual(once.call_count, 1)

    def test_retries_after_failed_smoke_and_cleans_output(self):
        bundle = self.dist / 'multibootusb'
        bundle.mkdir(parents=True)
        (bundle / 'broken.dll').write_text('x')
        self.work.mkdir(parents=True)
        (self.work / 'cache.bin').write_text('x')
        with patch.object(bw, 'build_once', side_effect=[
                'smoke check failed: exit code 1', None]) as once:
            bw.run_build(clean=True, skip_smoke=False, attempts=2)
        self.assertEqual(once.call_count, 2)
        self.assertFalse(bundle.exists())
        self.assertFalse(self.work.exists())

    def test_gives_up_after_last_attempt(self):
        with patch.object(bw, 'build_once',
                          return_value='PyInstaller failed with exit code 1') as once:
            with self.assertRaises(SystemExit) as ctx:
                bw.run_build(clean=True, skip_smoke=False, attempts=3)
        self.assertEqual(once.call_count, 3)
        self.assertIn('exit code 1', str(ctx.exception))

    def test_no_cleanup_after_final_failure(self):
        bundle = self.dist / 'multibootusb'
        bundle.mkdir(parents=True)
        with patch.object(bw, 'build_once', return_value='boom'):
            with self.assertRaises(SystemExit):
                bw.run_build(clean=True, skip_smoke=True, attempts=1)
        self.assertTrue(bundle.exists())


class ZipChecksumTests(unittest.TestCase):
    """#471/#490: make_zip() writes a sha256 file next to the archive."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dist = Path(self.tmp.name) / 'dist'
        bundle = self.dist / 'multibootusb'
        (bundle / 'data').mkdir(parents=True)
        (bundle / 'multibootusb.exe').write_bytes(b'MZ' + b'0' * 100)
        (bundle / 'data' / 'readme.txt').write_text('hi')
        patcher = patch.object(bw, 'DIST', self.dist)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_checksum_file_matches_archive_digest(self):
        archive = bw.make_zip('9.3.1')
        self.assertEqual(
            archive, self.dist / 'multibootusb-9.3.1-windows-x64.zip')
        checksum = self.dist / (archive.name + '.sha256')
        self.assertTrue(checksum.is_file())
        content = checksum.read_text(encoding='ascii')
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        self.assertEqual(content, '{}  {}\n'.format(digest, archive.name))
        self.assertRegex(
            content, r'^[0-9a-f]{64}  multibootusb-9\.3\.1-windows-x64\.zip\n$')


if __name__ == '__main__':
    unittest.main()