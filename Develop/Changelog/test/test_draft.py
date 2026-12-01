"""The draft: the checks the Rust editor's `draft` module carried."""

import os
import tempfile
import unittest

from changelog import draft, errors


class DraftTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.mkdtemp(prefix="plinth-changelog-draft-")

    def tearDown(self):
        for name in os.listdir(self.directory):
            os.remove(os.path.join(self.directory, name))

        os.rmdir(self.directory)

    def written(self, name, text):
        path = os.path.join(self.directory, name)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)

        return path

    def test_a_draft_states_its_category_scopes_and_breaking_field(self):
        path = self.written(
            "stated.md",
            "---\n"
            "summary: Fix the blocking read\n"
            "category: bugfix\n"
            'scope: ["cli", "rola"]\n'
            "breaking: true\n"
            "---\n"
            "\n"
            "The body.\n",
        )

        category, entry = draft.read(path)

        self.assertEqual(category, "bugfix")
        self.assertTrue(entry.breaking)
        self.assertEqual(",".join(entry.scopes), "cli,rola")
        self.assertEqual(entry.summary, "Fix the blocking read")
        self.assertEqual("\n".join(entry.body), "The body.")

    def test_a_scope_may_be_one_string_or_left_out(self):
        one = self.written(
            "one.md", "---\nsummary: S\ncategory: feature\nscope: cli\n---\n"
        )
        none = self.written("none.md", "---\nsummary: S\ncategory: feature\n---\n")

        self.assertEqual(",".join(draft.read(one)[1].scopes), "cli")
        self.assertEqual(draft.read(none)[1].scopes, [])

    def test_a_scope_may_be_written_as_a_block_list(self):
        path = self.written(
            "block.md",
            "---\nsummary: S\ncategory: feature\nscope:\n  - cli\n  - rola\n---\n",
        )

        self.assertEqual(",".join(draft.read(path)[1].scopes), "cli,rola")

    def test_a_summary_is_one_line(self):
        path = self.written(
            "folded.md",
            "---\nsummary: first\n  second\ncategory: bugfix\n---\n",
        )

        self.assertEqual(draft.read(path)[1].summary, "first second")

    def test_what_is_not_a_draft_is_refused(self):
        for name, text in (
            ("empty", ""),
            ("bare", "no front matter\n"),
            ("unclosed", "---\nsummary: S\ncategory: bugfix\n"),
            ("summary", "---\ncategory: bugfix\n---\n"),
            ("category", "---\nsummary: S\ncategory: nope\n---\n"),
            (
                "scope",
                '---\nsummary: S\ncategory: bugfix\nscope: ["a b"]\n---\n',
            ),
        ):
            path = self.written(f"{name}.md", text)

            with self.assertRaises(errors.Failure, msg=text):
                draft.read(path)

    def test_an_unknown_field_is_refused_rather_than_ignored(self):
        path = self.written(
            "unknown.md",
            "---\nsummary: S\ncategory: bugfix\nbreking: true\n---\n",
        )

        with self.assertRaises(errors.Failure):
            draft.read(path)

    def test_the_breaking_field_marks_a_change(self):
        path = self.written(
            "flag.md", "---\nsummary: S\ncategory: optimized\nbreaking: true\n---\n"
        )

        self.assertTrue(draft.read(path)[1].breaking)

    def test_breaking_is_not_a_category(self):
        path = self.written(
            "breaking.md",
            "---\nsummary: S\ncategory: breaking-bugfix\nbreaking: true\n---\n",
        )

        with self.assertRaises(errors.Failure):
            draft.read(path)

    def test_a_draft_that_is_not_there_is_an_io_failure(self):
        with self.assertRaises(errors.Failure):
            draft.read(os.path.join(self.directory, "__not_there.md"))


if __name__ == "__main__":
    unittest.main()
