import os
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import _7zip


ISO_PATH = os.path.join('tmp', 'ubuntu-18.04.1-desktop-amd64.iso')


class DescribeListFailureTests(unittest.TestCase):
    """#392/#469/#308/#395: 7z list failures must explain what to check."""

    def test_exit_status_2_with_stderr_reports_name_status_detail_and_advice(self):
        message = _7zip.describe_list_failure(
            ISO_PATH, 2,
            stderr_text='\nERROR: Data Error : ubuntu-18.04.1-desktop-amd64.iso\n')
        self.assertIn('ubuntu-18.04.1-desktop-amd64.iso', message)
        self.assertIn('exit status 2', message)
        self.assertIn('ERROR: Data Error', message)
        self.assertIn('corrupt or incomplete', message)
        self.assertIn('too old', message)
        self.assertIn('checksum', message.lower())
        self.assertIn('p7zip-full', message)

    def test_stderr_last_non_empty_line_wins_over_stdout(self):
        message = _7zip.describe_list_failure(
            'broken.iso', 2,
            stderr_text='WARNING: first line\nERROR: Can not open the file as archive\n\n   \n',
            stdout_text='ERROR: stdout line should not be used\n')
        self.assertIn('ERROR: Can not open the file as archive', message)
        self.assertNotIn('stdout line should not be used', message)
        self.assertNotIn('WARNING: first line', message)

    def test_stdout_error_line_used_when_stderr_is_empty(self):
        stdout = (
            '7-Zip [64] 16.02 : Copyright (c) 1999-2016 Igor Pavlov\n'
            'Listing archive: broken.iso\n'
            '--\n'
            'Path = broken.iso\n'
            'ERROR: Can not open the file as archive\n'
        )
        message = _7zip.describe_list_failure('broken.iso', 2, stdout_text=stdout)
        self.assertIn('ERROR: Can not open the file as archive', message)
        self.assertIn('broken.iso', message)
        self.assertIn('exit status 2', message)

    def test_stdout_cannot_spelling_is_also_recognised(self):
        message = _7zip.describe_list_failure(
            'broken.iso', 2, stdout_text='Cannot open the file as archive\n')
        self.assertIn('Cannot open the file as archive', message)

    def test_without_any_diagnostic_output_message_stays_clean(self):
        message = _7zip.describe_list_failure('broken.iso', 2)
        self.assertIn('broken.iso', message)
        self.assertIn('exit status 2', message)
        self.assertNotIn('7-Zip said', message)
        self.assertNotIn('None', message)
        self.assertTrue(message.endswith('(p7zip-full).'))

    def test_exit_status_127_reports_missing_7z_command(self):
        message = _7zip.describe_list_failure(
            'some/broken.iso', 127,
            stderr_text='sh: 1: 7z: not found\n')
        self.assertIn('broken.iso', message)
        self.assertIn('127', message)
        self.assertIn('not found', message.lower())
        self.assertIn('p7zip-full', message)
        self.assertIn('p7zip', message)
        self.assertNotIn('checksum', message.lower())

    def test_windows_style_path_still_extracts_bare_file_name(self):
        message = _7zip.describe_list_failure(
            'C:\\Users\\me\\Downloads\\ubuntu-18.04.iso', 2)
        self.assertIn('ubuntu-18.04.iso', message)


class ListIsoFailureTests(unittest.TestCase):
    """list_iso() must surface 7z stderr instead of the raw command string."""

    def _run(self, side_effect, **kwargs):
        with patch('scripts._7zip.os.path.exists', return_value=True), \
             patch('scripts._7zip.subprocess.check_output', side_effect=side_effect) as check, \
             patch('scripts.gen.log') as log_mock:
            if isinstance(side_effect, BaseException):
                try:
                    result = _7zip.list_iso('E:/isos/ubuntu-18.04.iso', **kwargs)
                except BaseException as exc:  # noqa: B036 - re-raised by caller
                    return exc, check, log_mock
                return result, check, log_mock
            # side_effect is a return value
            check.side_effect = None
            check.return_value = side_effect
            result = _7zip.list_iso('E:/isos/ubuntu-18.04.iso', **kwargs)
            return result, check, log_mock

    def test_expose_exception_raises_runtime_error_with_actionable_message(self):
        err = subprocess.CalledProcessError(
            2, '7z l "E:/isos/ubuntu-18.04.iso"',
            output=b'Listing archive: E:/isos/ubuntu-18.04.iso\n',
            stderr=b'ERROR: Data Error : ubuntu-18.04.iso\n')
        exc, check, log_mock = self._run(err, expose_exception=True)
        self.assertIsInstance(exc, RuntimeError)
        message = str(exc)
        self.assertIn('ubuntu-18.04.iso', message)
        self.assertIn('exit status 2', message)
        self.assertIn('checksum', message.lower())
        self.assertIn('ERROR: Data Error', message)
        self.assertIs(exc.__cause__, err)
        log_mock.assert_any_call(message)
        cmd = check.call_args[0][0]
        self.assertIn(' l ', cmd)
        self.assertNotIn('2>', cmd)
        self.assertIn('ubuntu-18.04.iso', cmd)

    def test_default_swallows_error_returns_empty_list_and_logs_message(self):
        err = subprocess.CalledProcessError(
            2, '7z l "E:/isos/ubuntu-18.04.iso"',
            output=b'', stderr=b'ERROR: Can not open the file as archive\n')
        result, check, log_mock = self._run(err)
        self.assertEqual(result, [])
        logged = ' '.join(str(call.args[0]) for call in log_mock.call_args_list)
        self.assertIn('ubuntu-18.04.iso', logged)
        self.assertIn('exit status 2', logged)
        self.assertIn('ERROR: Can not open the file as archive', logged)
        self.assertNotIn('returned non-zero exit status', logged)
        cmd = check.call_args[0][0]
        self.assertIn(' l ', cmd)
        self.assertNotIn('2>', cmd)
        kwargs = check.call_args[1]
        self.assertIs(kwargs.get('stderr'), subprocess.PIPE)
        self.assertIs(kwargs.get('stdin'), subprocess.DEVNULL)

    def test_missing_7z_binary_logs_install_hint(self):
        err = subprocess.CalledProcessError(
            127, '7z l "E:/isos/ubuntu-18.04.iso"',
            output=b'', stderr=b'sh: 1: 7z: not found\n')
        result, check, log_mock = self._run(err)
        self.assertEqual(result, [])
        logged = ' '.join(str(call.args[0]) for call in log_mock.call_args_list)
        self.assertIn('ubuntu-18.04.iso', logged)
        self.assertIn('not found', logged.lower())
        self.assertIn('p7zip', logged.lower())

    def test_expose_exception_for_other_errors_still_reraises_original(self):
        err = OSError('boom')
        exc, check, log_mock = self._run(err, expose_exception=True)
        self.assertIs(exc, err)
        log_mock.assert_any_call(err)

    def test_successful_output_is_parsed(self):
        output = (
            '7-Zip [64] 16.02 : Copyright (c) 1999-2016 Igor Pavlov : 2016-05-21\n'
            'Listing archive: E:/isos/good.iso\n'
            '--\n'
            'Path = E:/isos/good.iso\n'
            'Type = Iso\n'
            '   Date      Time    Attr         Size   Compressed  Name\n'
            '------------------- ----- ------------ ------------  ------------------------\n'
            '2020-01-01 00:00:00 ....A      1048576      1048576  casper/vmlinuz\n'
            '2020-01-01 00:00:00 D....            0            0  EFI\n'
            '2020-01-01 00:00:00 ....A          512          512  EFI/BOOT/BOOTX64.EFI\n'
            '------------------- ----- ------------ ------------  ------------------------\n'
        ).encode('utf-8')
        result, check, log_mock = self._run(output)
        self.assertEqual(result, ['casper/vmlinuz', 'EFI', 'EFI/BOOT/BOOTX64.EFI'])
        self.assertFalse(log_mock.called)
        cmd = check.call_args[0][0]
        self.assertIn(' l ', cmd)
        self.assertNotIn('2>', cmd)


if __name__ == '__main__':
    unittest.main()