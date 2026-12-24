import io
import os
import queue
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import osdriver


class ParseDdProgressTests(unittest.TestCase):
    """#400: GNU dd status lines must be parsed without locale assumptions."""

    def test_english_line_with_units(self):
        line = '123456 bytes (123 kB, 123 KiB) copied, 0.12 s, 1.0 MB/s\n'
        self.assertAlmostEqual(osdriver.parse_dd_progress(line, 123456), 100.0)
        self.assertAlmostEqual(osdriver.parse_dd_progress(line, 1234560), 10.0)

    def test_english_line_without_units(self):
        line = '12345678 bytes copied, 0.50 s, 24.7 MB/s\n'
        self.assertAlmostEqual(osdriver.parse_dd_progress(line, 123456780), 10.0)
        self.assertAlmostEqual(
            osdriver.parse_dd_progress('1024 bytes copied', 4096), 25.0)

    def test_partial_progress(self):
        line = '524288 bytes (524 kB, 512 KiB) copied, 0.1 s, 5.2 MB/s\n'
        self.assertAlmostEqual(
            osdriver.parse_dd_progress(line, 1048576), 50.0)

    def test_zero_bytes_copied(self):
        line = '0 bytes (0 B) copied, 0.0 s, 0.0 kB/s'
        self.assertEqual(osdriver.parse_dd_progress(line, 1024), 0.0)

    def test_clamps_when_dd_reports_more_than_total(self):
        self.assertEqual(osdriver.parse_dd_progress('4096 bytes copied', 1024),
                         100.0)

    def test_non_progress_lines_are_ignored(self):
        lines = [
            '',
            None,
            "dd: failed to open '/dev/sdb': Permission denied\n",
            '123+0 records in\n',
            '123+0 records out\n',
            '123456 字节 (123 kB, 123 KiB) 已复制，0.12 秒，1.0 MB/s\n',
            '123456 bytescopied',
            'abc bytes copied',
            '-1 bytes copied',
            "dd: error writing '/dev/sdb': No space left on device\n",
        ]
        for line in lines:
            self.assertIsNone(osdriver.parse_dd_progress(line, 1024), line)

    def test_non_positive_total_bytes_returns_none(self):
        line = '512 bytes copied'
        for total in (0, -1, None, 'n/a'):
            self.assertIsNone(osdriver.parse_dd_progress(line, total), total)


class AddDdPopenArgsTests(unittest.TestCase):
    """#400: dd must always emit untranslated (C locale) status lines."""

    def test_injects_c_locale_and_keeps_original_environment(self):
        original_path = os.environ.get('PATH') or os.environ.get('Path')
        kw_args = {}
        osdriver.Linux().add_dd_iso_image_popen_args(kw_args)
        env = kw_args['env']
        self.assertEqual(env['LC_ALL'], 'C')
        self.assertEqual(env['LANG'], 'C')
        self.assertIsNot(env, os.environ)
        self.assertEqual(env.get('PATH') or env.get('Path'), original_path)

    def test_preserves_caller_supplied_env_without_mutating_it(self):
        existing = {'PATH': '/usr/bin', 'FOO': 'bar'}
        kw_args = {'env': existing}
        osdriver.Linux().add_dd_iso_image_popen_args(kw_args)
        env = kw_args['env']
        self.assertEqual(env['FOO'], 'bar')
        self.assertEqual(env['PATH'], '/usr/bin')
        self.assertEqual(env['LC_ALL'], 'C')
        self.assertEqual(env['LANG'], 'C')
        self.assertNotIn('LC_ALL', existing)

    def test_does_not_modify_process_environment(self):
        before = (os.environ.get('LC_ALL'), os.environ.get('LANG'))
        osdriver.Linux().add_dd_iso_image_popen_args({})
        after = (os.environ.get('LC_ALL'), os.environ.get('LANG'))
        self.assertEqual(before, after)


class _FakeDDProcess:
    """Minimal stand-in for subprocess.Popen used by Base.dd_iso_image()."""

    def __init__(self, stderr_data=b'', returncode=0, running_polls=1):
        self.stderr = io.BytesIO(stderr_data)
        self.returncode = None
        self._returncode = returncode
        self._running_polls = running_polls
        self.signals = []

    def poll(self):
        if self._running_polls > 0:
            self._running_polls -= 1
            return None
        self.returncode = self._returncode
        return self.returncode

    def send_signal(self, sig):
        self.signals.append(sig)


class LinuxReadOutputTests(unittest.TestCase):

    def _run_readoutput(self, stderr_data, total_size):
        process = _FakeDDProcess(stderr_data)
        updates = []
        output_q = queue.Queue()
        with mock.patch.object(osdriver.time, 'sleep'):
            osdriver.Linux().dd_iso_image_readoutput(
                process, updates.append, total_size, output_q)
        return process, updates, output_q

    def test_progress_line_updates_gui(self):
        _, updates, output_q = self._run_readoutput(
            b'123456 bytes (123 kB, 123 KiB) copied, 0.12 s, 1.0 MB/s\n',
            246912)
        self.assertEqual(updates, [50.0])
        self.assertEqual(output_q.qsize(), 0)

    def test_localized_line_is_not_treated_as_progress(self):
        data = '123456 字节 (123 kB, 123 KiB) 已复制\n'.encode('utf-8')
        _, updates, output_q = self._run_readoutput(data, 123456)
        self.assertEqual(updates, [])
        self.assertEqual(output_q.qsize(), 1)

    def test_error_output_while_reading_progress_is_kept(self):
        data = (b"dd: warning: something odd\n"
                b'512 bytes copied, 0.01 s, 50 kB/s\n')
        _, updates, output_q = self._run_readoutput(data, 1024)
        self.assertEqual(updates, [50.0])
        self.assertEqual(output_q.get(), 'dd: warning: something odd')

    def test_error_output_is_capped(self):
        data = ''.join('dd: error line %d\n' % i for i in range(20)).encode()
        _, updates, output_q = self._run_readoutput(data, 1000)
        self.assertEqual(updates, [])
        self.assertEqual(output_q.qsize(), 16)
        self.assertEqual(output_q.get(), 'dd: error line 4')

    def test_closed_stderr_without_output(self):
        _, updates, output_q = self._run_readoutput(b'', 1000)
        self.assertEqual(updates, [])
        self.assertEqual(output_q.qsize(), 0)

    def test_process_gone_before_status_signal_still_collects_error(self):
        class _GoneProcess:
            def __init__(self):
                self.stderr = io.BytesIO(
                    b"dd: failed to open '/dev/sdb': Permission denied\n")

            def send_signal(self, sig):
                raise ProcessLookupError

        process = _GoneProcess()
        updates = []
        output_q = queue.Queue()
        with mock.patch.object(osdriver.time, 'sleep'):
            osdriver.Linux().dd_iso_image_readoutput(
                process, updates.append, 1000, output_q)
        self.assertEqual(updates, [])
        self.assertEqual(
            output_q.get(), "dd: failed to open '/dev/sdb': Permission denied")


class DdIsoImageProgressTests(unittest.TestCase):

    def _run_dd(self, process):
        popen_calls = []

        def fake_popen(cmd, **kwargs):
            popen_calls.append((cmd, kwargs))
            return process

        updates = []
        with mock.patch.object(osdriver.subprocess, 'Popen', fake_popen), \
                mock.patch.object(osdriver.os.path, 'getsize',
                                  return_value=2048), \
                mock.patch.object(osdriver.time, 'sleep'), \
                mock.patch.object(osdriver, 'log'):
            result = osdriver.Linux().dd_iso_image(
                '/tmp/test.iso', '/dev/sdb', updates.append, lambda text: None)
        return result, updates, popen_calls

    def test_success_reaches_100_percent_without_final_status_line(self):
        # dd may exit before it emits a final progress record.
        process = _FakeDDProcess(b'', returncode=0, running_polls=1)
        result, updates, _ = self._run_dd(process)
        self.assertIsNone(result)
        self.assertEqual(updates, [100.0])

    def test_success_reaches_100_percent_after_partial_progress(self):
        process = _FakeDDProcess(
            b'1024 bytes (1.0 kB, 1.0 KiB) copied, 0.11 s, 9.3 kB/s\n',
            returncode=0, running_polls=1)
        result, updates, _ = self._run_dd(process)
        self.assertIsNone(result)
        self.assertEqual(updates, [50.0, 100.0])

    def test_failure_returns_error_without_reporting_100(self):
        process = _FakeDDProcess(
            b"dd: error writing '/dev/sdb': No space left on device\n",
            returncode=1, running_polls=1)
        result, updates, _ = self._run_dd(process)
        self.assertEqual(
            result, "dd: error writing '/dev/sdb': No space left on device")
        self.assertEqual(updates, [])

    def test_popen_receives_c_locale_environment(self):
        process = _FakeDDProcess(b'', returncode=0, running_polls=1)
        _, _, popen_calls = self._run_dd(process)
        cmd, kwargs = popen_calls[0]
        self.assertEqual(
            cmd, ['dd', 'if=/tmp/test.iso', 'of=/dev/sdb', 'bs=1M',
                  'oflag=sync'])
        self.assertEqual(kwargs['env']['LC_ALL'], 'C')
        self.assertEqual(kwargs['env']['LANG'], 'C')


if __name__ == '__main__':
    unittest.main()