import unittest

from elite_dangerous_rich_presence.util import (
    is_version_current,
    parse_release_version,
)


class ReleaseVersionTests(unittest.TestCase):
    def test_parses_two_part_tag_used_by_legacy_startup_checker(self):
        self.assertEqual(parse_release_version("v5.13"), (5, 13, 0))

    def test_parses_current_5_14_2_patch_release_tag(self):
        self.assertEqual(parse_release_version("v5.14.2"), (5, 14, 2))

    def test_previous_release_is_older_than_5_14_2(self):
        self.assertFalse(is_version_current("5.14.1", "v5.14.2"))

    def test_parses_three_part_release_tags(self):
        self.assertEqual(parse_release_version("v5.12.1"), (5, 12, 1))

    def test_two_part_installed_version_is_older_than_new_minor_release(self):
        self.assertFalse(is_version_current("5.12", "v5.13"))

    def test_same_two_part_version_is_current(self):
        self.assertTrue(is_version_current("5.13", "v5.13"))

    def test_patch_release_is_newer(self):
        self.assertFalse(is_version_current("5.12", "v5.12.1"))

    def test_two_part_release_compares_equal_to_zero_patch(self):
        self.assertTrue(is_version_current("5.13", "v5.13.0"))

    def test_rejects_invalid_release_tag(self):
        with self.assertRaises(ValueError):
            parse_release_version("latest")


if __name__ == "__main__":
    unittest.main()
