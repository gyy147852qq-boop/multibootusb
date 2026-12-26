import os
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import _7zip
from scripts import iso


ISO_PATH = 'E:/isos/ubuntu-18.04.1-desktop-amd64.iso'


class DescribeExtractFailureTests(unittest.TestCase):
    """A failed `7z x` must explain what could have gone wrong."""

    def test_nonzero_exit_reports_name_status_detail_and_advice(self):
        message = _7zip.describe_extract_failure(
            ISO_PATH, 2,
            stderr_text='\nERROR: Disk full : ubuntu-18.04.1-desktop-amd64.iso\n')
        self.assertIn('ubuntu-18.04.1-desktop-amd64.iso', message)
        self.assertIn('exit status 2', message)
        self.assertIn('ERROR: Disk full', message)
        self.assertIn('corrupt or incomplete', message)
        self.assertIn('USB disk may be full or read-only', message)
        self.assertIn('checksum', message.lower())
        self.assertIn('p7zip-full', message)

    def test_stderr_last_non_empty_line_wins(self):
        message = _7zip.describe_extract_failure(
            'broken.iso', 2,
            stderr_text='WARNING: ignored\nERROR: Data Error : broken.iso\n\n',
            stdout_text='ERROR: stdout error should not be used\n')
        self.assertIn('ERROR: Data Error : broken.iso', message)
        self.assertNotIn('stdout error should not be used', message)

    def test_stdout_error_line_used_when_stderr_empty(self):
        message = _7zip.describe_extract_failure(
            'broken.iso', 2, stdout_text='Extracting archive\nCannot open the file as archive\n')
        self.assertIn('Cannot open the file as archive', message)

    def test_exit_status_127_reports_missing_7z(self):
        message = _7zip.describe_extract_failure(
            ISO_PATH, 127, stderr_text='sh: 1: 7z: not found\n')
        self.assertIn('exit status 127', message)
        self.assertIn('not found', message.lower())
        self.assertIn('p7zip-full', message)

    def test_without_diagnostics_message_has_no_empty_detail(self):
        message = _7zip.describe_extract_failure('broken.iso', 2)
        self.assertNotIn('7-Zip said', message)
        self.assertNotIn('None', message)


class ExtractIsoFailureTests(unittest.TestCase):
    """extract_iso() must not silently ignore a failed 7z extraction."""

    def test_nonzero_exit_raises_runtime_error_with_diagnostics(self):
        err = subprocess.CalledProcessError(
            2, '7z x broken.iso',
            output=b'Extracting archive\n',
            stderr=b'ERROR: Can not open the file as archive\n')
        with patch('scripts._7zip.platform.system', return_value='Linux'), \
             patch('scripts._7zip.os.path.exists', return_value=True), \
             patch('scripts._7zip.subprocess.check_output', side_effect=err) as run, \
             patch('scripts._7zip.gen.log') as log_mock:
            with self.assertRaises(RuntimeError) as ctx:
                _7zip.extract_iso(ISO_PATH, 'E:/usb')

        message = str(ctx.exception)
        self.assertIn('ubuntu-18.04.1-desktop-amd64.iso', message)
        self.assertIn('exit status 2', message)
        self.assertIn('ERROR: Can not open the file as archive', message)
        self.assertIn('corrupt or incomplete', message)
        self.assertIs(ctx.exception.__cause__, err)
        log_mock.assert_any_call(message)
        cmd = run.call_args[0][0]
        self.assertIn(' x -y -o', cmd)
        self.assertIn('ubuntu-18.04.1-desktop-amd64.iso', cmd)
        self.assertNotIn('2>', cmd)
        kwargs = run.call_args[1]
        self.assertIs(kwargs.get('stderr'), subprocess.PIPE)
        self.assertIs(kwargs.get('stdin'), subprocess.DEVNULL)
        self.assertTrue(kwargs.get('shell'))

    def test_success_returns_true_and_keeps_7z_output_captured(self):
        with patch('scripts._7zip.platform.system', return_value='Linux'), \
             patch('scripts._7zip.os.path.exists', return_value=True), \
             patch('scripts._7zip.subprocess.check_output', return_value=b'') as run:
            result = _7zip.extract_iso(ISO_PATH, 'E:/usb')
        self.assertTrue(result)
        cmd = run.call_args[0][0]
        self.assertNotIn('2>', cmd)
        self.assertIn(' -ssc- ', cmd)

    def test_pattern_extraction_keeps_filter_and_recursive_flag(self):
        with patch('scripts._7zip.platform.system', return_value='Linux'), \
             patch('scripts._7zip.os.path.exists', return_value=True), \
             patch('scripts._7zip.subprocess.check_output', return_value=b'') as run:
            result = _7zip.extract_iso(ISO_PATH, 'E:/usb', pattern='*.cfg')
        self.assertTrue(result)
        cmd = run.call_args[0][0]
        self.assertIn('*.cfg', cmd)
        self.assertIn(' -r', cmd)

    def test_missing_source_iso_returns_false_without_running_7z(self):
        with patch('scripts._7zip.os.path.exists', return_value=False), \
             patch('scripts._7zip.subprocess.check_output') as run, \
             patch('scripts._7zip.gen.log'):
            result = _7zip.extract_iso(ISO_PATH, 'E:/usb')
        self.assertFalse(result)
        run.assert_not_called()


class ConfigExtractionFailureTests(unittest.TestCase):
    """Distro detection still gets a chance to fall back when 7z cannot probe cfg files."""

    def test_extract_cfg_file_stops_probing_after_first_extract_failure(self):
        with patch('scripts._7zip.extract_iso', side_effect=RuntimeError('7z failed')) as extract:
            iso.extract_cfg_file(ISO_PATH)
        self.assertEqual(extract.call_count, 1)

    def test_extract_cfg_file_extracts_all_patterns_when_they_succeed(self):
        with patch('scripts._7zip.extract_iso', return_value=True) as extract:
            iso.extract_cfg_file(ISO_PATH)
        self.assertEqual(extract.call_count, 4)
        patterns = [call.kwargs.get('pattern') for call in extract.call_args_list]
        self.assertEqual(patterns, ['*.cfg', '*.txt', '*isolinux.bin', '*.lst'])


if __name__ == '__main__':
    unittest.main()