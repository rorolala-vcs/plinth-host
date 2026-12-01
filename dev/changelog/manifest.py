"""The version a manifest states, read and replaced without rewriting the file.

The manifest is the tree's own, comments and order included, so it is edited as text rather than
parsed and written back: a round trip through an XML tree would lose the reasons the sections
carry. Only the inside of the `<Version>` element moves.
"""

import re

from . import errors

# The element a project states its version with. A single element with text inside it, which is
# what the project writes; `VersionPrefix` is the other spelling MSBuild reads the same way.
_ELEMENT = re.compile(r"<(Version|VersionPrefix)>([^<]*)</\1>")


def version(path: str, text: str) -> str | None:
    """The version the manifest states, or nothing when it states none.

    Raises a `Failure` when the element holds something that is not one literal value.
    """
    found = _ELEMENT.search(text)

    if found is None:
        return None

    value = found.group(2).strip()

    if not value:
        raise errors.manifest(path, "`<Version>` is empty")

    if "&" in value or "$(" in value:
        raise errors.manifest(path, "`<Version>` is not a literal value")

    return value


def set_version(path: str, text: str, new: str) -> str:
    """`text` with the version the manifest states replaced by `new`.

    Raises a `Failure` when the manifest states no version to replace.
    """
    found = _ELEMENT.search(text)

    if found is None:
        raise errors.no_version_in_manifest(path)

    start = found.start(2)
    end = found.end(2)

    return text[:start] + new + text[end:]
