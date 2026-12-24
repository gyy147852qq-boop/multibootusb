import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.usb import bytes2human


class Bytes2HumanTests(unittest.TestCase):
    """#438: sizes are 1024-based, so they must use IEC prefixes."""

    def test_bytes_keep_plain_suffix(self):
        self.assertEqual(bytes2human(0), '0B')
        self.assertEqual(bytes2human(512), '512B')

    def test_kibibytes(self):
        self.assertEqual(bytes2human(1024), '1.0KiB')
        self.assertEqual(bytes2human(1536), '1.5KiB')

    def test_binary_prefixes(self):
        cases = [
            (1024 ** 2, '1.0MiB'),
            (1024 ** 3, '1.0GiB'),
            (1024 ** 4, '1.0TiB'),
            (1024 ** 5, '1.0PiB'),
            (1024 ** 6, '1.0EiB'),
            (1024 ** 7, '1.0ZiB'),
            (1024 ** 8, '1.0YiB'),
        ]
        for value, expected in cases:
            self.assertEqual(bytes2human(value), expected)

    def test_never_uses_ambiguous_decimal_prefix(self):
        for exponent in range(1, 9):
            text = bytes2human(1024 ** exponent)
            self.assertTrue(text.endswith('iB'), text)

    def test_invalid_input_returns_unknown(self):
        self.assertEqual(bytes2human('not a number'), 'Unknown')
        self.assertEqual(bytes2human(None), 'Unknown')


if __name__ == '__main__':
    unittest.main()
