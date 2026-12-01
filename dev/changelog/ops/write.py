"""`write`: the draft, merged into the version the manifest is at.

The merge is a rewrite of the whole details file, so it is assembled in a scratch file and renamed
over it; the summary at the repository root is generated from the details in the same run. The draft
is consumed on success: it is one pending entry, and a draft left behind would be written again by
the next run.
"""

import os
import sys

from .. import draft, errors
from ..document import Document
from ..paths import CHANGELOG, DETAILS, Workspace
from . import (
    ensure_unmodified,
    read_text,
    refuse_unmatched,
    write_changelog,
)


def run(args: list[str], allow_dirty: bool) -> int:
    """Merges the draft into the details, and consumes it."""
    refuse_unmatched(args, "write")

    workspace = Workspace.discover()
    draft_path = workspace.draft

    if not os.path.isfile(draft_path):
        print(f"no draft at {draft_path}; nothing to write", file=sys.stderr)

        return 0

    category, entry = draft.read(draft_path)
    summary = entry.summary
    version = workspace.version()

    ensure_unmodified(workspace, allow_dirty, [DETAILS, CHANGELOG])

    original = read_text(workspace.details)
    document = Document.parse(original)

    document.add_entry(version, category, entry)

    write_changelog(workspace, original, document.render())

    try:
        os.remove(draft_path)
    except OSError as error:
        raise errors.io(
            "removing the draft the changelog was written from",
            f"{draft_path}: {error}",
        ) from error

    print(f"wrote `{summary}` into {version} (Unreleased)", file=sys.stderr)

    return 0
