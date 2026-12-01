"""The manifest version, the version a run writes, and the date an archive seals."""

import unittest

from changelog import date, errors, manifest, version

MANIFEST = "Plinth.Contract/Plinth.Contract.csproj"

SAMPLE = (
    '<Project Sdk="Microsoft.NET.Sdk">\r\n'
    "  <PropertyGroup>\r\n"
    "    <LangVersion>latest</LangVersion>\r\n"
    "    <Version>0.19.0</Version>\r\n"
    "  </PropertyGroup>\r\n"
    "  <ItemGroup>\r\n"
    '    <PackageReference Include="Avalonia" Version="12.1.3" />\r\n'
    "  </ItemGroup>\r\n"
    "</Project>\r\n"
)


class ManifestTests(unittest.TestCase):
    def test_the_version_element_is_the_one_read(self):
        self.assertEqual(manifest.version(MANIFEST, SAMPLE), "0.19.0")

    def test_a_package_version_is_not_the_manifest_version(self):
        self.assertIsNone(manifest.version(MANIFEST, "<Project />\n"))

    def test_version_prefix_is_read_too(self):
        self.assertEqual(
            manifest.version(MANIFEST, "<VersionPrefix>1.2.3</VersionPrefix>"),
            "1.2.3",
        )

    def test_only_the_version_element_moves(self):
        updated = manifest.set_version(MANIFEST, SAMPLE, "0.20.0")

        self.assertIn("<Version>0.20.0</Version>", updated)
        self.assertIn('Version="12.1.3"', updated)
        self.assertEqual(manifest.version(MANIFEST, updated), "0.20.0")

    def test_a_manifest_without_a_version_has_none_to_replace(self):
        with self.assertRaises(errors.Failure):
            manifest.set_version(MANIFEST, "<Project />\n", "0.20.0")

    def test_a_version_that_is_not_a_literal_value_is_not_read(self):
        with self.assertRaises(errors.Failure):
            manifest.version(MANIFEST, "<Version>$(Version)</Version>")


class VersionTests(unittest.TestCase):
    def test_three_numbers_are_a_version(self):
        for value in ("0.1.0", "1.2.3", "10.20.30", "0.0.0"):
            self.assertEqual(version.parse(value), value)

    def test_a_pre_release_and_a_build_suffix_are_part_of_the_version(self):
        for value in (
            "1.0.0-alpha",
            "1.0.0-alpha.1",
            "1.0.0+build.7",
            "1.0.0-rc.1+build",
        ):
            self.assertEqual(version.parse(value), value)

    def test_what_is_not_three_numbers_is_refused(self):
        for value in ("", "1", "1.2", "1.2.3.4", "1..3", "a.b.c", "1.2.x", "01.2.3"):
            with self.assertRaises(errors.Failure, msg=value):
                version.parse(value)

    def test_what_cannot_be_written_into_the_manifest_is_refused(self):
        for value in (
            "1.2.3 ",
            "1.2.3\n",
            '1.2.3"',
            "1.2.3\\",
            "1.2.3-",
            "1.2.3-rc_1",
        ):
            with self.assertRaises(errors.Failure, msg=value):
                version.parse(value)


class DateTests(unittest.TestCase):
    def test_the_epoch_is_the_first_of_january_1970(self):
        self.assertEqual(date.civil_from_days(0), "1970-01-01")
        self.assertEqual(date.civil_from_days(1), "1970-01-02")

    def test_a_leap_day_is_the_twenty_ninth_of_february(self):
        self.assertEqual(date.civil_from_days(11_016), "2000-02-29")

    def test_an_ordinary_date_is_read_from_the_day_count(self):
        self.assertEqual(date.civil_from_days(20_751), "2026-10-25")
        self.assertEqual(date.civil_from_days(20_752), "2026-10-26")

    def test_the_year_end_rolls_over(self):
        self.assertEqual(date.civil_from_days(20_453), "2025-12-31")
        self.assertEqual(date.civil_from_days(20_454), "2026-01-01")


if __name__ == "__main__":
    unittest.main()
