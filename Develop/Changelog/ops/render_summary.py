"""`render-summary`: `CHANGELOG.md` regenerated from the details.

The summary is a function of the details, so this is the command to run after a hand edit of a
title, a scope or the breaking flag, the parts the summary names. It writes the summary only when
its bytes would change, and it does not refuse a file with changes of its own: a hand edit of the
details is the input it is rendering rather than a change it would mix its rewrite into.
"""

import os
import sys

from .. import document, errors
from ..paths import DETAILS, Workspace
from . import read_text, refuse_unmatched, replace_atomically


def run(args: list[str], allow_dirty: bool) -> int:
    """Writes `CHANGELOG.md` from `Develop/CHANGELOG-DETAILS.md`."""
    refuse_unmatched(args, "render-summary")

    workspace = Workspace.discover()
    details_path = workspace.details

    if not os.path.isfile(details_path):
        raise errors.details_missing(details_path)

    try:
        with open(details_path, encoding="utf-8") as handle:
            details = handle.read()
    except OSError as error:
        raise errors.io("reading the details", f"{details_path}: {error}") from error

    summarized = document.summary(details, DETAILS)
    original = read_text(workspace.changelog)
    changed = original != summarized

    replace_atomically(
        workspace.changelog,
        workspace.backup,
        workspace.rewrite,
        original,
        summarized,
    )

    if changed:
        print(f"rendered {workspace.changelog} from {DETAILS}", file=sys.stderr)
    else:
        print(f"{workspace.changelog} is already up to date", file=sys.stderr)

    return 0
