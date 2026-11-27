import unittest

from shipper import parse_size, should_rotate


class TestParseSize(unittest.TestCase):
    def test_plain_bytes(self):
        self.assertEqual(parse_size("512"), 512)

    def test_decimal_megabytes(self):
        self.assertEqual(parse_size("10mb"), 10_000_000)

    def test_binary_gibibytes(self):
        # Production rotation limit from config/shipper.toml.
        self.assertEqual(parse_size("2GiB"), 2 * 1024 ** 3)

    def test_rotate_at_limit(self):
        self.assertTrue(should_rotate(1000, "1kb"))


if __name__ == "__main__":
    unittest.main()
