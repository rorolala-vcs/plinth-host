"""The changelog: versions, the categories under them, and the entries those hold.

A document is kept as the text before its first version plus the versions themselves, so the parts
the editor is not writing are carried through untouched. Only the version a `write` adds to and the
one an `archive` seals are parsed into categories and entries; the rest is preserved line for line.

The shape is the one the project agreed on:

```markdown
# 0.1.0 (Unreleased)

## Bugfix

### 1. **\\[BREAKING!\\]** [`cli`] Summary

Content.
```

A version writes only the categories it has entries for. Within a category, the entries are
rewritten in this order: breaking first, then by the scope hierarchy, then by summary, with the
numbers reassigned from one.

What is written here is the details: the document a person edits. The root `CHANGELOG.md` is
derived from it by `summary`, which keeps the title, versions and categories and turns each entry
into a list item linking to the paragraph it holds in the details.
"""

from __future__ import annotations

from . import errors

# The categories a version may hold, in the order they are written.
CATEGORIES = ("bugfix", "optimized", "feature", "refactor")

# The heading each category is written under.
HEADINGS = {
    "bugfix": "Bugfix",
    "optimized": "Optimized",
    "feature": "Feature",
    "refactor": "Refactor",
}


def from_heading(text: str) -> str | None:
    """The category a heading names, if it names one."""
    folded = _ascii_fold(text)

    for category in CATEGORIES:
        if _ascii_fold(HEADINGS[category]) == folded:
            return category

    return None


def from_draft(text: str) -> str:
    """The category a draft names.

    Breaking is not a category: a draft says what kind of change it is here and whether it is
    incompatible with the `breaking` field, so the four names never grow a fifth spelling.
    """
    category = from_heading(text.strip())

    if category is None:
        raise errors.invalid_category(text.strip())

    return category


class Entry:
    """One entry under a category."""

    def __init__(
        self,
        breaking: bool,
        scopes: list[str],
        summary: str,
        body: list[str],
        heading_level: int = 0,
        number: int = 0,
    ) -> None:
        self.breaking = breaking
        self.scopes = scopes
        self.summary = summary
        self.body = body
        self.heading_level = heading_level
        self.number = number

    @staticmethod
    def from_heading(text: str, heading_level: int) -> Entry | None:
        """The entry a title names, if the title is an entry's."""
        digits = 0
        while digits < len(text) and text[digits].isascii() and text[digits].isdigit():
            digits += 1

        if digits == 0:
            return None

        try:
            number = int(text[:digits])
        except ValueError:
            return None

        rest = text[digits:]

        if not rest.startswith("."):
            return None

        rest = rest[1:]

        if rest:
            if not rest.startswith(" "):
                return None

            rest = rest[1:]

        rest = rest.lstrip()

        breaking, rest = _strip_breaking(rest)
        scopes, rest = _parse_scopes(rest)

        return Entry(
            breaking=breaking,
            scopes=scopes,
            summary=rest.strip(),
            body=[],
            heading_level=heading_level,
            number=number,
        )

    def title(self) -> str:
        """The title after the number: the breaking marker, the scopes and the summary."""
        title = ""

        if self.breaking:
            title += "**\\[BREAKING!\\]**"

        for scope in self.scopes:
            if title:
                title += " "

            title += f"[`{scope}`]"

        if self.summary:
            if title:
                title += " "

            title += self.summary

        return title

    def anchor(self) -> str:
        """The anchor of the heading this entry writes, as the details spell it."""
        return slug(f"{self.number}. {self.title()}")

    def render(self, number: int) -> str:
        """The entry as it is written, under `number`."""
        title = f"{'#' * self.heading_level} {number}."
        rest = self.title()

        if rest:
            title += " " + rest

        body = "\n".join(self.body).strip()

        if not body:
            return title

        return f"{title}\n\n{body}"

    def compare(self, other: Entry) -> int:
        """The order entries are written in: breaking first, then scopes, then summary."""
        if self.breaking != other.breaking:
            return -1 if self.breaking else 1

        order = _compare_scopes(self.scopes, other.scopes)
        if order != 0:
            return order

        order = _compare(self.summary.lower(), other.summary.lower())
        if order != 0:
            return order

        return _compare(self.summary, other.summary)


class Version:
    """One version of the changelog."""

    def __init__(
        self, level: int, version: str, released: str | None, body: list[str]
    ) -> None:
        self.level = level
        self.version = version
        # Nothing while the version is open; the UTC date it was archived on once it is sealed.
        self.released = released
        self.body = body

    def heading(self) -> str:
        """The heading this version writes."""
        status = "Unreleased" if self.released is None else self.released

        return f"{'#' * self.level} {self.version} ({status})"


class Document:
    """A changelog file."""

    def __init__(self) -> None:
        # The text before the first version: a title, an introduction, anything carried through.
        self.before: list[str] = []
        # The versions, in the order they are written.
        self.versions: list[Version] = []

    @staticmethod
    def parse(text: str) -> Document:
        """Reads `text` as a changelog.

        A version is a heading ending in `(Unreleased)` or `(YYYY-MM-DD)`. A version-like heading at
        a level deeper than the version it appears under is part of that version's body rather than
        a new version.
        """
        document = Document()

        for line in lines(text):
            line = line.rstrip()

            found = version_heading(line)

            if found is not None and (
                not document.versions or found[0] <= document.versions[-1].level
            ):
                level, version, released = found
                document.versions.append(Version(level, version, released, []))
                continue

            if document.versions:
                document.versions[-1].body.append(line)
            else:
                document.before.append(line)

        return document

    def render(self) -> str:
        """The document as it is written."""
        blocks = []

        before = "\n".join(self.before)
        if before.strip():
            blocks.append(before.strip())

        for version in self.versions:
            block = version.heading()
            body = "\n".join(version.body).strip()

            if body:
                block += "\n\n" + body

            blocks.append(block)

        if not blocks:
            return ""

        return "\n\n".join(blocks) + "\n"

    def render_summary(self, path: str) -> str:
        """The document as the summary writes it.

        The title, the versions and the categories are the details'; each entry is a numbered list
        item whose title links to the paragraph the entry holds in the details at `path`.
        """
        blocks = []

        before = "\n".join(self.before)
        if before.strip():
            blocks.append(before.strip())

        slugs = Slugs()

        for version in self.versions:
            block = version.heading()
            body = VersionBody.parse(version.body, version.level).render_summary(
                path, slugs
            )

            if body.strip():
                block += "\n\n" + body.strip()

            blocks.append(block)

        if not blocks:
            return ""

        return "\n\n".join(blocks) + "\n"

    def add_entry(self, version: str, category: str, entry: Entry) -> None:
        """Adds `entry` under `category` to `version`, opening the version when it is not there."""
        index = self._ensure_unreleased(version)
        level = self.versions[index].level
        body = VersionBody.parse(self.versions[index].body, level)

        body.add_entry(category, entry)
        body.sort()

        self.versions[index].body = lines(body.render())

    def archive_newest(self, date: str) -> str:
        """Seals the newest version still marked `(Unreleased)` on `date`, and answers its version."""
        index = next(
            (
                index
                for index, version in enumerate(self.versions)
                if version.released is None
            ),
            None,
        )

        if index is None:
            raise errors.no_unreleased()

        version = self.versions[index]
        body = VersionBody.parse(version.body, version.level)

        body.sort()
        version.body = lines(body.render())
        version.released = date

        return version.version

    def _ensure_unreleased(self, version: str) -> int:
        """The index of `version`'s open section, opening one when there is none."""
        for index, current in enumerate(self.versions):
            if current.version == version:
                if current.released is None:
                    return index

                raise errors.archived(version)

        for current in self.versions:
            if current.released is None:
                raise errors.stale_unreleased(current.version, version)

        level = self.versions[0].level if self.versions else 1
        self.versions.insert(0, Version(level, version, None, []))

        return 0


class VersionBody:
    """One version's body, split into the categories it recognizes and the text it does not."""

    def __init__(self, version_level: int) -> None:
        self.version_level = version_level
        # The text before the first category.
        self.intro: list[str] = []
        # The categories, in the order they were read.
        self.categories: list[CategorySection] = []
        # The text after the last category.
        self.outro: list[str] = []

    @staticmethod
    def parse(source: list[str], version_level: int) -> VersionBody:
        """Reads `source` as the body of a version written at `version_level`."""
        body = VersionBody(version_level)
        index = 0

        while index < len(source):
            found = heading(source[index])

            if (
                found is not None
                and found[0] > version_level
                and from_heading(found[1]) is not None
            ):
                break

            body.intro.append(source[index])
            index += 1

        if index == len(source):
            return body

        found = heading(source[index])
        category_level = found[0] if found is not None else version_level + 1

        while index < len(source):
            found = heading(source[index])

            if found is None:
                body.outro.append(source[index])
                index += 1
                continue

            level, text = found
            category = from_heading(text)

            if category is None or level != category_level:
                body.outro.append(source[index])
                index += 1
                continue

            start = index
            index += 1

            while index < len(source):
                following = heading(source[index])

                if (
                    following is not None
                    and following[0] == category_level
                    and from_heading(following[1]) is not None
                ):
                    break

                index += 1

            body.categories.append(parse_category(source[start:index], category, level))

        return body

    def add_entry(self, category: str, entry: Entry) -> None:
        """Adds `entry` under `category`, opening the category when it is not there."""
        index = next(
            (
                index
                for index, section in enumerate(self.categories)
                if section.category == category
            ),
            None,
        )

        if index is None:
            level = (
                self.categories[0].level if self.categories else self.version_level + 1
            )
            self.categories.append(CategorySection(category, level))
            index = len(self.categories) - 1

        self.categories[index].add_entry(entry)
        self.categories.sort(key=lambda section: CATEGORIES.index(section.category))

    def sort(self) -> None:
        """Puts the categories and their entries in the order a version writes."""
        self.categories.sort(key=lambda section: CATEGORIES.index(section.category))

        for section in self.categories:
            section.sort_entries()

    def render(self) -> str:
        """The body as it is written."""
        blocks = []

        intro = "\n".join(self.intro)
        if intro.strip():
            blocks.append(intro.strip())

        for section in sorted(
            self.categories, key=lambda section: CATEGORIES.index(section.category)
        ):
            if (
                not section.entries
                and not "\n".join(section.intro).strip()
                and not ("\n".join(section.outro).strip())
            ):
                continue

            blocks.append(section.render())

        outro = "\n".join(self.outro)
        if outro.strip():
            blocks.append(outro.strip())

        return "\n\n".join(blocks)

    def render_summary(self, path: str, slugs: Slugs) -> str:
        """The body as the summary writes it: the same intro, categories and outro, with each
        entry a link instead of a paragraph."""
        blocks = []

        intro = "\n".join(self.intro)
        if intro.strip():
            blocks.append(intro.strip())

        for section in sorted(
            self.categories, key=lambda section: CATEGORIES.index(section.category)
        ):
            if (
                not section.entries
                and not "\n".join(section.intro).strip()
                and not ("\n".join(section.outro).strip())
            ):
                continue

            blocks.append(section.render_summary(path, slugs))

        outro = "\n".join(self.outro)
        if outro.strip():
            blocks.append(outro.strip())

        return "\n\n".join(blocks)


class CategorySection:
    """One category under a version."""

    def __init__(self, category: str, level: int) -> None:
        self.category = category
        self.level = level
        # The text between the heading and the first entry.
        self.intro: list[str] = []
        # The entries, in the order they were read.
        self.entries: list[Entry] = []
        # The text after the last entry.
        self.outro: list[str] = []

    def add_entry(self, entry: Entry) -> None:
        """Adds `entry`, at the level the section's entries are written at."""
        entry.heading_level = (
            self.entries[0].heading_level if self.entries else self.level + 1
        )
        self.entries.append(entry)
        self.sort_entries()

    def sort_entries(self) -> None:
        """Puts the entries in the order a category writes."""
        self.entries.sort(key=_sort_key)

    def render(self) -> str:
        """The section as it is written."""
        blocks = [f"{'#' * self.level} {HEADINGS[self.category]}"]

        intro = "\n".join(self.intro)
        if intro.strip():
            blocks.append(intro.strip())

        for index, entry in enumerate(self.entries):
            blocks.append(entry.render(index + 1))

        outro = "\n".join(self.outro)
        if outro.strip():
            blocks.append(outro.strip())

        return "\n\n".join(blocks)

    def render_summary(self, path: str, slugs: Slugs) -> str:
        """The section as the summary writes it: its entries as a numbered list, each linking to
        the paragraph the details hold."""
        blocks = [f"{'#' * self.level} {HEADINGS[self.category]}"]

        intro = "\n".join(self.intro)
        if intro.strip():
            blocks.append(intro.strip())

        if self.entries:
            items = [
                f"{entry.number}. {entry.title()}. "
                f"[See details]({path}#{slugs.take(entry.anchor())})"
                for entry in self.entries
            ]
            blocks.append("\n".join(items))

        outro = "\n".join(self.outro)
        if outro.strip():
            blocks.append(outro.strip())

        return "\n\n".join(blocks)


class Slugs:
    """The anchors a summary has handed out.

    GitHub suffixes the second heading with the same anchor with `-1`, the third with `-2`, and so
    on. The same is done here so a link lands on the heading it names even when two entries are
    titled alike.
    """

    def __init__(self) -> None:
        self.seen: dict[str, int] = {}

    def take(self, base: str) -> str:
        """The anchor for `base`, suffixed when it is not the first of its name."""
        seen = self.seen.get(base, 0)
        anchor = base if seen == 0 else f"{base}-{seen}"

        self.seen[base] = seen + 1

        return anchor


def summary(details: str, path: str) -> str:
    """The summary of `details`, with each entry linking to the details at `path`.

    The details are read back from their text rather than taken from an in-memory document, so the
    numbers and anchors a summary names are the ones the file actually spells.
    """
    return Document.parse(details).render_summary(path)


def slug(text: str) -> str:
    """The anchor GitHub gives a heading with `text`.

    GitHub lowercases the heading, drops everything that is not a letter, a number, `_`, `-` or a
    space, and turns each space into a hyphen. The rule is reproduced rather than approximated so a
    summary's link lands on the heading it was written from.
    """
    kept = "".join(
        character for character in text if character.isalnum() or character in " -_"
    )

    return kept.lower().replace(" ", "-")


def parse_category(segment: list[str], category: str, level: int) -> CategorySection:
    """The category `segment` is, read from its heading and the lines under it."""
    entry_level = min(
        (
            found[0]
            for found in (heading(line) for line in segment)
            if found is not None
            and found[0] > level
            and Entry.from_heading(found[1], found[0]) is not None
        ),
        default=level + 1,
    )

    section = CategorySection(category, level)
    current: Entry | None = None
    stopped = False

    for line in segment[1:]:
        if not stopped:
            found = heading(line)

            if found is not None:
                heading_level, text = found

                if heading_level == entry_level:
                    entry = Entry.from_heading(text, heading_level)

                    if entry is not None:
                        if current is not None:
                            section.entries.append(current)

                        current = entry
                        continue

                    stopped = True
                elif heading_level <= level:
                    stopped = True

        if stopped:
            if current is not None:
                section.entries.append(current)
                current = None

            section.outro.append(line)
        elif current is not None:
            current.body.append(line)
        else:
            section.intro.append(line)

    if current is not None:
        section.entries.append(current)

    return section


def heading(line: str) -> tuple[int, str] | None:
    """A heading line, as its level and its text."""
    trimmed = line.strip()
    level = len(trimmed) - len(trimmed.lstrip("#"))

    if level == 0:
        return None

    rest = trimmed[level:]

    if not rest.startswith(" "):
        return None

    text = rest[1:].strip()

    if not text:
        return None

    return level, text


def version_heading(line: str) -> tuple[int, str, str | None] | None:
    """A version heading, as its level, its version and the date it was sealed on."""
    found = heading(line)

    if found is None:
        return None

    level, text = found
    close = text.rfind(")")

    if close < 0 or close + 1 != len(text):
        return None

    open_ = text[:close].rfind("(")

    if open_ < 0:
        return None

    version = text[:open_].strip()

    if not version:
        return None

    status = text[open_ + 1 : close]

    if _ascii_fold(status) == "unreleased":
        return level, version, None

    if is_iso_date(status):
        return level, version, status

    return None


def is_iso_date(text: str) -> bool:
    """Whether `text` is a date as `archive` writes it."""
    if not text.isascii() or len(text) != 10:
        return False

    if text[4] != "-" or text[7] != "-":
        return False

    if not (text[:4].isdigit() and text[5:7].isdigit() and text[8:].isdigit()):
        return False

    month = int(text[5:7])
    day = int(text[8:])

    return 1 <= month <= 12 and 1 <= day <= 31


def lines(text: str) -> list[str]:
    """`text` split the way Rust's `lines()` splits it: on newlines, without the last empty one."""
    if not text:
        return []

    parts = text.split("\n")

    if parts and parts[-1] == "":
        parts.pop()

    return [part[:-1] if part.endswith("\r") else part for part in parts]


def _strip_breaking(rest: str) -> tuple[bool, str]:
    """`rest` without a breaking marker, and whether one was there."""
    for marker in (
        "**\\[BREAKING!\\]**",
        "**[BREAKING!]**",
        "\\[BREAKING!\\]",
        "[BREAKING!]",
    ):
        if rest.startswith(marker):
            return True, rest[len(marker) :].lstrip()

    return False, rest


def _parse_scopes(rest: str) -> tuple[list[str], str]:
    """The scopes a title starts with, and the text after them.

    A scope is written as `` [`name`] ``. Only the backticked form is read, so a summary that
    starts with an ordinary bracket (a link, for instance) is left as the summary.
    """
    scopes = []

    while True:
        trimmed = rest.lstrip()

        if not trimmed.startswith("[`"):
            break

        after_open = trimmed[2:]
        end = after_open.find("`]")

        if end < 0:
            break

        scope = after_open[:end]

        if not scope or any(
            character in "[]`" or character.isspace() for character in scope
        ):
            break

        scopes.append(scope)
        rest = after_open[end + 2 :]

    return scopes, rest


def _compare_scopes(left: list[str], right: list[str]) -> int:
    """The order two scope hierarchies are written in.

    Each level is compared as a word, case-insensitively, and the first level that differs decides.
    A hierarchy that is the beginning of another comes first.
    """
    for one, other in zip(left, right):
        order = _compare(one.lower(), other.lower())

        if order != 0:
            return order

        order = _compare(one, other)

        if order != 0:
            return order

    return _compare_number(len(left), len(right))


def _compare_number(left: int, right: int) -> int:
    """The order two counts are written in."""
    return (left > right) - (left < right)


def _ascii_fold(text: str) -> str:
    """`text` with its ASCII letters lowercased and every other character left alone."""
    return "".join(
        character.lower() if character.isascii() else character for character in text
    )


def _compare(left: str, right: str) -> int:
    """The order two strings are written in."""
    if left < right:
        return -1

    if left > right:
        return 1

    return 0


def _sort_key(entry: Entry):  # noqa: ANN202 - a comparison key, not a callable a caller uses
    """The order entries are written in, as a key `list.sort` reads."""
    return _Key(entry)


class _Key:
    """An entry's place in the order, compared by `Entry.compare`."""

    def __init__(self, entry: Entry) -> None:
        self.entry = entry

    def __lt__(self, other: _Key) -> bool:
        return self.entry.compare(other.entry) < 0
