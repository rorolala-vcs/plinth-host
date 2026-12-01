"""`archive`: the newest open version, dated and sealed.

What is sealed is the first version still marked `(Unreleased)`, the one a release is being made
from, rather than a version looked up from the manifest. The two agree in the usual order, and
sealing the section that is open is what makes a version bumped before its archive still
releasable. The summary at the repository root is generated from the details in the same run.
"""

import sys

from .. import date
from ..document import Document
from ..paths import CHANGELOG, DETAILS, Workspace
from . import ensure_unmodified, read_text, refuse_unmatched, write_changelog


def run(args: list[str], allow_dirty: bool) -> int:
    """Dates the newest open version, seals it, and regenerates the summary."""
    refuse_unmatched(args, "archive")

    workspace = Workspace.discover()
    ensure_unmodified(workspace, allow_dirty, [DETAILS, CHANGELOG])

    today = date.today_utc()
    original = read_text(workspace.details)
    document = Document.parse(original)

    version = document.archive_newest(today)

    write_changelog(workspace, original, document.render())

    print(f"archived {version} ({today})", file=sys.stderr)

    return 0
