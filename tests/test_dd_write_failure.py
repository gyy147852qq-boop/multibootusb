import io
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import config
from scripts import imager
from scripts import mbusb_gui
from scripts import osdriver


class _FakeDDProcess:
    def __init__(self, stderr_data=b'', returncode=0, running_polls=0):
        self.stderr = io.BytesIO(stderr_data)
        self.returncode = None
        self._returncode = returncode
        self._running_polls = running_polls

    def poll(self):
        if self._running_polls > 0:
            self._running_polls -= 1
            return None
        self.returncode = self._returncode
        return self.returncode

    def send_signal(self, sig):
        pass


class FastExitDdReportingTests(unittest.TestCase):
    """#368: a failed dd must never be reported as a successful write."""

    def _run_dd(self, process):
        updates = []
        with patch.object(osdriver.subprocess, 'Popen',
                          return_value=process), \
                patch.object(osdriver.os.path, 'getsize',
                             return_value=2048), \
                patch.object(osdriver.time, 'sleep'), \
                patch.object(osdriver, 'log'):
            result = osdriver.Linux().dd_iso_image(
                '/tmp/test.iso', '/dev/sdb', updates.append,
                lambda text: None)
        return result, updates

    def test_nonzero_return_with_empty_output_is_an_error(self):
        result, updates = self._run_dd(
            _FakeDDProcess(b'', returncode=1, running_polls=0))
        self.assertIsNotNone(result)
        self.assertIn('status 1', result)
        self.assertEqual(updates, [])

    def test_unread_stderr_of_fast_failure_is_drained(self):
        result, updates = self._run_dd(_FakeDDProcess(
            b"dd: failed to open '/dev/sdb': Permission denied\n",
            returncode=1, running_polls=0))
        self.assertEqual(
            result, "dd: failed to open '/dev/sdb': Permission denied")
        self.assertEqual(updates, [])

    def test_fast_success_still_reaches_100(self):
        result, updates = self._run_dd(
            _FakeDDProcess(b'', returncode=0, running_polls=0))
        self.assertIsNone(result)
        self.assertEqual(updates, [100.0])

    def test_interpret_result_never_returns_empty_for_failure(self):
        linux = osdriver.Linux()
        self.assertIsNone(
            linux.dd_iso_image_interpret_result(0, []))
        message = linux.dd_iso_image_interpret_result(2, [])
        self.assertTrue(message)
        self.assertIn('status 2', message)


class ImagerErrorPropagationTests(unittest.TestCase):


    def test_empty_error_string_is_treated_as_failure(self):
        fake_thread = MagicMock()
        log = MagicMock()
        with patch.object(imager.progressbar, 'ProgressBar',
                          return_value=MagicMock()), \
                patch.object(config, 'usb_disk', '/dev/sdb'), \
                patch.object(config, 'image_path', '/tmp/test.iso'), \
                patch.object(osdriver, 'find_mounted_partitions_on',
                             return_value=[]), \
                patch.object(osdriver, 'dd_iso_image', return_value=''), \
                patch.object(imager, 'log', log):
            imager._dd_iso_image(fake_thread)
        fake_thread.set_error.assert_called_once()
        message = fake_thread.set_error.call_args.args[0]
        self.assertTrue(message)
        self.assertTrue(any('Error writing iso image' in str(c)
                            for c in log.call_args_list))
        self.assertFalse(any('ISO has been written' in str(c)
                             for c in log.call_args_list))

    def test_success_logs_written_when_error_is_none(self):
        fake_thread = MagicMock()
        log = MagicMock()
        with patch.object(imager.progressbar, 'ProgressBar',
                          return_value=MagicMock()), \
                patch.object(config, 'usb_disk', '/dev/sdb'), \
                patch.object(config, 'image_path', '/tmp/test.iso'), \
                patch.object(osdriver, 'find_mounted_partitions_on',
                             return_value=[]), \
                patch.object(osdriver, 'dd_iso_image', return_value=None), \
                patch.object(imager, 'log', log):
            imager._dd_iso_image(fake_thread)
        fake_thread.set_error.assert_not_called()
        self.assertTrue(any('ISO has been written' in str(c)
                            for c in log.call_args_list))

    def test_wrapper_turns_exception_into_error(self):
        fake_thread = MagicMock()
        with patch.object(imager, '_dd_iso_image',
                          side_effect=RuntimeError('device busy')), \
                patch.object(imager, 'log'):
            imager.dd_iso_image(fake_thread)
        values = [c.args[0] for c in fake_thread.set_error.call_args_list]
        self.assertIsNone(values[0])
        self.assertIn('device busy', values[-1])


class DdGuiErrorTests(unittest.TestCase):

    def _dd_finished(self, error):
        fake = MagicMock()
        fake.progress_thread_dd.error = error
        box = MagicMock()
        with patch.object(mbusb_gui.QtWidgets, 'QMessageBox',
                          return_value=box):
            mbusb_gui.AppGui.dd_finished(fake)
        fake.ui_enable_controls.assert_called_once()
        return box.setText.call_args.args[0]

    def test_dd_finished_shows_failure_for_error(self):
        title = self._dd_finished('dd exited with status 1')
        self.assertIn('Failed to write', title)

    def test_dd_finished_shows_failure_for_empty_error_string(self):
        title = self._dd_finished('')
        self.assertIn('Failed to write', title)

    def test_dd_finished_shows_success_for_none(self):
        title = self._dd_finished(None)
        self.assertIn('succesfully written', title)

    def test_dd_progress_forwards_worker_exception(self):
        fake = MagicMock()
        fake.error = None
        fake.thread = MagicMock()
        fake.thread.isRunning.return_value = False
        fake.thread.isFinished.return_value = True
        fake.thread.error = RuntimeError('worker boom')
        with patch.object(mbusb_gui.time, 'sleep'):
            mbusb_gui.DD_Progress.run(fake)
        self.assertEqual(fake.error, 'worker boom')
        fake.finished.emit.assert_called_once()


if __name__ == '__main__':
    unittest.main()