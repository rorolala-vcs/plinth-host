"""The commands, one to a module.

What the handlers share lives here rather than in each of them: the refusal of a rewrite over files
that already have changes, reading a file that may not be there, writing a file in one rename, and
writing the details with the summary regenerated from them.

The command modules are imported at the end of this file, after the helpers they read: a module that
imports the package it lives in finds the helpers already defined, whatever order the imports would
otherwise take.
"""

import os
import sys

from .. import errors, git
from ..document import summary
from ..paths import DETAILS, Workspace

__all__ = [
    "COMMANDS",
    "archive",
    "ensure_unmodified",
    "get_version",
    "read_text",
    "render_summary",
    "replace_atomically",
    "set_version",
    "write",
    "write_changelog",
    "write_reset",
]


def refuse_unmatched(args: list[str], command: str) -> None:
    """Refuses a run whose command was left with words it does not know."""
    if args:
        raise errors.unknown_argument(command, args)


def ensure_unmodified(
    workspace: Workspace, allow_dirty: bool, rewritten: list[str]
) -> None:
    """Refuses a run when one of the files it rewrites already has changes of its own, unless the
    run asked to go on.

    The paths are relative to the repository root, and the ones the command is about to replace: a
    change to any other path is not one the rewrite would be mixed into.
    """
    if allow_dirty:
        return

    changed = git.changed(git.porcelain(workspace.root), rewritten)

    if changed:
        raise errors.dirty_rewrite("\n".join(changed))


def read_text(path: str) -> str:
    """A file as text, where not being there is the empty file."""
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        return ""
    except OSError as error:
        raise errors.io("reading a file", f"{path}: {error}") from error


def replace_atomically(
    target: str, backup: str, rewrite: str, original: str, rewritten: str
) -> None:
    """Replaces a file: a backup of the original first, then the rewrite, then one rename.

    The rename is what makes the change atomic: a reader sees the file before the rewrite or the
    file after it, never a file being written. A rewrite that would write the same bytes back is
    not made at all, so a run that changed nothing leaves no backup behind.
    """
    if original == rewritten:
        return

    try:
        with open(backup, "w", encoding="utf-8", newline="") as handle:
            handle.write(original)
    except OSError as error:
        raise errors.io("writing the backup", f"{backup}: {error}") from error

    try:
        with open(rewrite, "w", encoding="utf-8", newline="") as handle:
            handle.write(rewritten)
    except OSError as error:
        raise errors.io("writing the rewrite", f"{rewrite}: {error}") from error

    try:
        os.replace(rewrite, target)
    except OSError as error:
        raise errors.io(
            "replacing the file", f"{rewrite} -> {target}: {error}"
        ) from error


def write_changelog(workspace: Workspace, original: str, details: str) -> None:
    """Writes the details, and regenerates the summary from the bytes written.

    The summary is read back out of the details rather than taken from the in-memory document, so
    it names the numbers and headings the file actually holds. A summary that cannot be written
    puts the details back: the draft has not been consumed, and a rerun would otherwise add the
    entry a second time.
    """
    summarized = summary(details, DETAILS)
    summary_original = read_text(workspace.changelog)

    replace_atomically(
        workspace.details,
        workspace.details_backup,
        workspace.details_rewrite,
        original,
        details,
    )

    try:
        replace_atomically(
            workspace.changelog,
            workspace.backup,
            workspace.rewrite,
            summary_original,
            summarized,
        )
    except errors.Failure as error:
        try:
            with open(workspace.details, "w", encoding="utf-8", newline="") as handle:
                handle.write(original)
        except OSError as restore:
            print(
                f"the summary could not be written ({error.message}) and the details could "
                f"not be put back: {restore}",
                file=sys.stderr,
            )

        raise


from . import (  # noqa: E402 - after the helpers the command modules read
    archive,
    get_version,
    render_summary,
    set_version,
    write,
    write_reset,
)

COMMANDS = {
    "archive": archive.run,
    "get-version": get_version.run,
    "render-summary": render_summary.run,
    "set-version": set_version.run,
    "write": write.run,
    "write-reset": write_reset.run,
}
