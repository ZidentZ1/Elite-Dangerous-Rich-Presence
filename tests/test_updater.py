"""Unit tests for release-version parsing."""

import unittest

from elite_dangerous_rich_presence.updater import parse_version


class VersionParsingTests(unittest.TestCase):
    def test_two_part_version(self):
        self.assertEqual(parse_version("5.12"), (5, 12, 0))

    def test_three_part_release_tag(self):
        self.assertEqual(parse_version("v5.12.0"), (5, 12, 0))

    def test_patch_version_compares_numerically(self):
        self.assertGreater(parse_version("v5.12.1"), parse_version("v5.12.0"))

    def test_major_and_minor_versions_compare_numerically(self):
        self.assertGreater(parse_version("v5.13.0"), parse_version("v5.12.9"))

    def test_invalid_tag_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_version("release-latest")


if __name__ == "__main__":
    unittest.main()
