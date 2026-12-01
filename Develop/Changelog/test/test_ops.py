"""The git refusal, and the one-rename write the commands go through."""

import os
import tempfile
import unittest

from Changelog import git
from Changelog.ops import replace_atomically

REWRITTEN = ["CHANGELOG.md", "Develop/CHANGELOG-DETAILS.md"]


class GitTests(unittest.TestCase):
    def test_a_clean_tree_has_no_changed_rewrite(self):
        for porcelain in ("", "  \n\n", " \n\t\n"):
            self.assertEqual(git.changed(porcelain, REWRITTEN), [])

    def test_a_rewritten_file_with_changes_is_named(self):
        self.assertEqual(
            git.changed(" M CHANGELOG.md\n", REWRITTEN), [" M CHANGELOG.md"]
        )
        self.assertEqual(
            git.changed("?? Develop/CHANGELOG-DETAILS.md\n", REWRITTEN),
            ["?? Develop/CHANGELOG-DETAILS.md"],
        )

    def test_a_change_to_another_path_is_not_the_runs_business(self):
        for porcelain in (
            " M README.md\n?? src/main.py\n",
            " M dev/OLD-CHANGELOG-DETAILS.md\n",
        ):
            self.assertEqual(git.changed(porcelain, REWRITTEN), [])

    def test_a_rename_of_a_rewritten_file_is_a_change(self):
        self.assertEqual(
            len(
                git.changed(
                    "R  Develop/CHANGELOG-DETAILS.md -> Develop/OLD-DETAILS.md\n", REWRITTEN
                )
            ),
            1,
        )


class ReplaceTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.mkdtemp(prefix="plinth-changelog-replace-")
        self.target = os.path.join(self.directory, "CHANGELOG.md")
        self.backup = os.path.join(self.directory, "__CHANGELOG_BACKUP.md")
        self.rewrite = os.path.join(self.directory, "__CHANGELOG_REWRITE.md")

    def tearDown(self):
        for name in os.listdir(self.directory):
            os.remove(os.path.join(self.directory, name))

        os.rmdir(self.directory)

    def test_a_rewrite_that_would_write_the_same_bytes_is_not_made(self):
        with open(self.target, "w", encoding="utf-8", newline="") as handle:
            handle.write("same\n")

        replace_atomically(self.target, self.backup, self.rewrite, "same\n", "same\n")

        self.assertFalse(os.path.exists(self.backup))
        self.assertFalse(os.path.exists(self.rewrite))

    def test_a_rewrite_leaves_the_original_beside_the_new_file(self):
        with open(self.target, "w", encoding="utf-8", newline="") as handle:
            handle.write("old\n")

        replace_atomically(self.target, self.backup, self.rewrite, "old\n", "new\n")

        with open(self.target, encoding="utf-8", newline="") as handle:
            self.assertEqual(handle.read(), "new\n")

        with open(self.backup, encoding="utf-8", newline="") as handle:
            self.assertEqual(handle.read(), "old\n")

        self.assertFalse(os.path.exists(self.rewrite))


if __name__ == "__main__":
    unittest.main()
