"""`write-reset`: the draft, emptied back to its template."""

import sys

from .. import errors
from ..paths import Workspace
from . import refuse_unmatched

# The draft a person fills in before `write`.
#
# The comments are there to be read and are ignored by the reader; the empty summary is what `write`
# refuses until it is filled in, which keeps the template from being written by accident.
DRAFT_TEMPLATE = (
    "---\n"
    "# What changed, in one line.\n"
    'summary: ""\n'
    "# bugfix | optimized | feature | refactor\n"
    "category: bugfix\n"
    '# The scopes this touches, primary first: ["app", "rola", "bring"].\n'
    "scope: []\n"
    "# Whether this is an incompatible change.\n"
    "breaking: false\n"
    "---\n"
    "\n"
)


def run(args: list[str], allow_dirty: bool) -> int:
    """Writes the template over whatever the draft held."""
    refuse_unmatched(args, "write-reset")

    workspace = Workspace.discover()
    draft = workspace.draft

    try:
        with open(draft, "w", encoding="utf-8", newline="") as handle:
            handle.write(DRAFT_TEMPLATE)
    except OSError as error:
        raise errors.io("writing the draft", f"{draft}: {error}") from error

    print(f"reset {draft}", file=sys.stderr)

    return 0
