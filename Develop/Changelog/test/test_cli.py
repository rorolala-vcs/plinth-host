"""The six commands, run end to end in a repository of their own."""

import os
import shutil
import subprocess
import tempfile
import unittest

from Changelog import main

MANIFEST = "Plinth.Contract/Plinth.Contract.csproj"

PROJECT = (
    '<Project Sdk="Microsoft.NET.Sdk">\n'
    "  <PropertyGroup>\n"
    "    <Version>0.19.0</Version>\n"
    "  </PropertyGroup>\n"
    "</Project>\n"
)


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="plinth-changelog-cli-")
        self.addCleanup(shutil.rmtree, self.root, True)
        self.previous = os.getcwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, self.previous)

        os.makedirs(os.path.join(self.root, "Plinth.Contract"))
        os.makedirs(os.path.join(self.root, "Develop"))

        with open(os.path.join(self.root, MANIFEST), "w", encoding="utf-8") as handle:
            handle.write(PROJECT)

        subprocess.run(["git", "init", "-q"], check=True, cwd=self.root)
        subprocess.run(["git", "add", MANIFEST], check=True, cwd=self.root)
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.com",
                "commit",
                "-qm",
                "start",
            ],
            check=True,
            cwd=self.root,
        )

    def read(self, name):
        with open(
            os.path.join(self.root, name), encoding="utf-8", newline=""
        ) as handle:
            return handle.read()

    def write(self, name, text):
        with open(
            os.path.join(self.root, name), "w", encoding="utf-8", newline=""
        ) as handle:
            handle.write(text)

    def test_get_version_prints_the_manifest_version(self):
        self.assertEqual(main.main(["get-version"]), 0)

    def test_get_version_says_there_is_none_by_its_status(self):
        self.write(MANIFEST, "<Project />\n")

        self.assertEqual(main.main(["get-version"]), 10)

    def test_set_version_moves_the_manifest(self):
        self.assertEqual(main.main(["set-version", "0.20.0"]), 0)
        self.assertIn("<Version>0.20.0</Version>", self.read(MANIFEST))

    def test_set_version_refuses_a_version_it_cannot_write(self):
        self.assertEqual(main.main(["set-version", "1.2"]), 1)
        self.assertIn("<Version>0.19.0</Version>", self.read(MANIFEST))

    def test_set_version_without_a_version_is_refused(self):
        self.assertEqual(main.main(["set-version"]), 1)

    def test_write_reset_writes_the_template(self):
        self.assertEqual(main.main(["write-reset"]), 0)
        self.assertIn("summary:", self.read("__CHANGELOG_DRAFT.md"))

    def test_the_draft_is_written_into_the_open_version_and_consumed(self):
        self.assertEqual(main.main(["write-reset"]), 0)
        self.write(
            "__CHANGELOG_DRAFT.md",
            "---\nsummary: Fix the blocking read\ncategory: bugfix\n"
            'scope: ["cli"]\nbreaking: false\n---\n\nThe body.\n',
        )

        self.assertEqual(main.main(["write"]), 0)

        details = self.read("Develop/CHANGELOG-DETAILS.md")
        self.assertIn("# 0.19.0 (Unreleased)", details)
        self.assertIn("### 1. [`cli`] Fix the blocking read", details)
        self.assertIn("The body.", details)
        self.assertFalse(os.path.exists("__CHANGELOG_DRAFT.md"))

        summary = self.read("CHANGELOG.md")
        self.assertIn(
            "[See details](Develop/CHANGELOG-DETAILS.md#1-cli-fix-the-blocking-read)",
            summary,
        )

    def test_a_dirty_rewrite_is_refused_until_the_run_allows_it(self):
        self.assertEqual(main.main(["write-reset"]), 0)
        self.write(
            "__CHANGELOG_DRAFT.md",
            "---\nsummary: S\ncategory: bugfix\n---\n",
        )

        self.assertEqual(main.main(["write"]), 0)
        self.assertEqual(main.main(["write"]), 0)

        # The details now have changes of their own, so a second entry waits.
        self.assertEqual(main.main(["write-reset"]), 0)
        self.write(
            "__CHANGELOG_DRAFT.md",
            "---\nsummary: Second\ncategory: feature\n---\n",
        )
        self.assertEqual(main.main(["write"]), 1)
        self.assertEqual(main.main(["write", "--allow-dirty"]), 0)

        self.assertIn("Second", self.read("Develop/CHANGELOG-DETAILS.md"))

    def test_archive_seals_the_open_version(self):
        self.assertEqual(main.main(["write-reset"]), 0)
        self.write("__CHANGELOG_DRAFT.md", "---\nsummary: S\ncategory: bugfix\n---\n")
        self.assertEqual(main.main(["write"]), 0)
        self.assertEqual(main.main(["archive", "--allow-dirty"]), 0)

        details = self.read("Develop/CHANGELOG-DETAILS.md")
        self.assertIn("# 0.19.0 (", details)
        self.assertNotIn("(Unreleased)", details)

    def test_render_summary_needs_details(self):
        self.assertEqual(main.main(["render-summary"]), 1)

    def test_an_unknown_command_is_named(self):
        self.assertEqual(main.main(["nope"]), 2)

    def test_naming_nothing_shows_the_help(self):
        self.assertEqual(main.main([]), 1)


if __name__ == "__main__":
    unittest.main()
