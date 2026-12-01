"""The changelog document: the checks the Rust editor's `document` module carried."""

import unittest

from Changelog import document, errors
from Changelog.document import Document, Entry, summary


def entry(breaking, scopes, text, body):
    """An entry with `body` written as lines."""
    return Entry(
        breaking=breaking,
        scopes=list(scopes),
        summary=text,
        body=body.split("\n") if body else [],
    )


class DocumentTests(unittest.TestCase):
    def test_an_entry_opens_a_version_and_a_category(self):
        parsed = Document.parse("")
        parsed.add_entry("0.1.0", "bugfix", entry(False, [], "Summary", "Content."))

        self.assertEqual(
            parsed.render(),
            "# 0.1.0 (Unreleased)\n\n## Bugfix\n\n### 1. Summary\n\nContent.\n",
        )

    def test_a_version_writes_only_the_categories_it_has_entries_for(self):
        parsed = Document.parse("")
        parsed.add_entry("0.1.0", "bugfix", entry(False, [], "Fixed", ""))

        rendered = parsed.render()

        self.assertIn("## Bugfix", rendered)
        for other in ("## Optimized", "## Feature", "## Refactor"):
            self.assertNotIn(other, rendered)

    def test_breaking_entries_come_first_then_scopes_then_summaries(self):
        text = (
            "# 0.1.0 (Unreleased)\n"
            "\n"
            "## Bugfix\n"
            "\n"
            "### 1. [`zeta`] Later\n"
            "\n"
            "### 2. [`alpha`] First\n"
            "\n"
            "### 3. **\\[BREAKING!\\]** [`omega`] Breaking\n"
        )
        parsed = Document.parse(text)
        parsed.archive_newest("2026-10-25")

        self.assertEqual(
            parsed.render(),
            "# 0.1.0 (2026-10-25)\n"
            "\n"
            "## Bugfix\n"
            "\n"
            "### 1. **\\[BREAKING!\\]** [`omega`] Breaking\n"
            "\n"
            "### 2. [`alpha`] First\n"
            "\n"
            "### 3. [`zeta`] Later\n",
        )

    def test_scopes_are_compared_level_by_level(self):
        entries = sorted(
            [
                entry(False, ["beta"], "B", ""),
                entry(False, ["alpha", "z"], "AZ", ""),
                entry(False, ["alpha", "a"], "AA", ""),
                entry(True, ["zeta"], "Breaking", ""),
            ],
            key=document._sort_key,
        )

        self.assertEqual(
            [one.summary for one in entries], ["Breaking", "AA", "AZ", "B"]
        )

    def test_categories_are_written_in_the_order_the_readme_states(self):
        parsed = Document.parse(
            "# 0.1.0 (Unreleased)\n\n## Feature\n\n### 1. F\n\n## Bugfix\n\n### 1. B\n"
        )
        parsed.archive_newest("2026-10-25")

        rendered = parsed.render()

        self.assertLess(
            rendered.find("## Bugfix"), rendered.find("## Feature"), rendered
        )

    def test_a_sealed_version_cannot_be_written_to(self):
        parsed = Document.parse("# 0.1.0 (Unreleased)\n")
        parsed.archive_newest("2026-10-25")

        with self.assertRaises(errors.Failure) as raised:
            parsed.add_entry("0.1.0", "bugfix", entry(False, [], "S", ""))

        self.assertIn("already archived", raised.exception.message)

    def test_a_version_the_manifest_left_behind_is_refused(self):
        parsed = Document.parse("# 0.1.0 (Unreleased)\n")

        with self.assertRaises(errors.Failure) as raised:
            parsed.add_entry("0.2.0", "bugfix", entry(False, [], "S", ""))

        self.assertIn("still has `0.1.0` unreleased", raised.exception.message)

    def test_archiving_seals_the_newest_open_version_and_leaves_the_others_alone(self):
        text = (
            "# 0.2.0 (Unreleased)\n\n## Feature\n\n### 1. New\n"
            "\n"
            "# 0.1.0 (2025-01-01)\n\n## Bugfix\n\n### 1. Old\n"
        )
        parsed = Document.parse(text)

        self.assertEqual(parsed.archive_newest("2026-10-25"), "0.2.0")

        rendered = parsed.render()
        self.assertIn("# 0.2.0 (2026-10-25)", rendered)
        self.assertIn("# 0.1.0 (2025-01-01)", rendered)
        self.assertIn("### 1. Old", rendered)

    def test_there_is_nothing_to_archive_when_no_version_is_open(self):
        parsed = Document.parse("# 0.1.0 (2025-01-01)\n")

        with self.assertRaises(errors.Failure):
            parsed.archive_newest("2026-10-25")

    def test_an_entrys_body_is_carried_through_a_rewrite(self):
        text = (
            "# 0.1.0 (Unreleased)\n\n## Bugfix\n\n### 1. Summary\n"
            "\nA body.\n\n#### A deeper heading\n\nMore.\n"
        )
        parsed = Document.parse(text)
        parsed.archive_newest("2026-10-25")

        rendered = parsed.render()
        self.assertIn("A body.", rendered)
        self.assertIn("#### A deeper heading", rendered)
        self.assertIn("More.", rendered)

    def test_an_entry_title_is_read_back(self):
        read = Entry.from_heading("1. **\\[BREAKING!\\]** [`cli`] [`vault`] Summary", 3)

        self.assertTrue(read.breaking)
        self.assertEqual(",".join(read.scopes), "cli,vault")
        self.assertEqual(read.summary, "Summary")
        self.assertEqual(read.heading_level, 3)

    def test_a_title_that_is_not_numbered_is_not_an_entry(self):
        for text in ("Summary", "1.5 Things", "2026-10-25"):
            self.assertIsNone(Entry.from_heading(text, 3), text)

    def test_a_title_writes_the_breaking_marker_before_the_scopes(self):
        made = entry(True, ["cli", "rola"], "Summary", "")
        made.heading_level = 3

        self.assertEqual(
            made.render(2), "### 2. **\\[BREAKING!\\]** [`cli`] [`rola`] Summary"
        )

    def test_a_document_with_a_title_keeps_it(self):
        text = "# Changelog\n\nAll notable changes.\n\n# 0.1.0 (Unreleased)\n"
        parsed = Document.parse(text)
        parsed.add_entry("0.1.0", "bugfix", entry(False, [], "S", ""))

        self.assertTrue(
            parsed.render().startswith("# Changelog\n\nAll notable changes.")
        )

    def test_a_summary_links_each_entry_to_its_paragraph_in_the_details(self):
        text = (
            "# Changelog\n\nAll notable changes.\n\n"
            "# 0.1.0 (Unreleased)\n\n## Bugfix\n\n"
            "### 1. **\\[BREAKING!\\]** [`cli`] [`rola`] Fix it\n\nThe body.\n\n"
            "### 2. [`vault`] Summary\n\nMore.\n"
        )

        self.assertEqual(
            summary(text, "Develop/CHANGELOG-DETAILS.md"),
            "# Changelog\n\nAll notable changes.\n\n"
            "# 0.1.0 (Unreleased)\n\n## Bugfix\n\n"
            "1. **\\[BREAKING!\\]** [`cli`] [`rola`] Fix it. "
            "[See details](Develop/CHANGELOG-DETAILS.md#1-breaking-cli-rola-fix-it)\n"
            "2. [`vault`] Summary. "
            "[See details](Develop/CHANGELOG-DETAILS.md#2-vault-summary)\n",
        )

    def test_a_summary_leaves_out_the_bodies(self):
        text = "# 0.1.0 (Unreleased)\n\n## Bugfix\n\n### 1. Summary\n\nA body.\n"
        rendered = summary(text, "details.md")

        self.assertIn("1. Summary. [See details](details.md#1-summary)", rendered)
        self.assertNotIn("A body.", rendered)

    def test_a_repeated_heading_gets_the_suffix_github_gives_it(self):
        text = (
            "# 0.1.0 (Unreleased)\n\n## Bugfix\n\n### 1. Same\n\n"
            "## Feature\n\n### 1. Same\n"
        )
        rendered = summary(text, "details.md")

        self.assertIn("details.md#1-same)", rendered)
        self.assertIn("details.md#1-same-1)", rendered)

    def test_an_anchor_drops_punctuation_and_lowercases(self):
        self.assertEqual(
            document.slug("1. **\\[BREAKING!\\]** [`app`] It's [done]."),
            "1-breaking-app-its-done",
        )


if __name__ == "__main__":
    unittest.main()
