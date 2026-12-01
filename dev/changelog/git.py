"""Whether the files a run rewrites have changes of their own.

A changelog is rewritten by replacing the whole file, and a version is set by rewriting a manifest
line. Both are safe only on files whose changes are the ones being made, so the check is a refusal
rather than an attempt to guess which changes were the user's. The rest of the tree is not this
check's business: a change to a path a run does not write is not one a rewrite would be mixed into.
"""

import subprocess

from . import errors


def porcelain(root: str) -> str:
    """The working tree's changes, one porcelain line per path.

    Porcelain rather than a plain `diff HEAD`: it names untracked files as well, which are exactly
    the ones a first changelog appears as.
    """
    try:
        finished = subprocess.run(
            ["git", "-C", root, "status", "--porcelain"],
            capture_output=True,
            check=False,
        )
    except OSError as error:
        raise errors.tool("git", str(error)) from error

    if finished.returncode != 0:
        raise errors.status("git", finished.returncode)

    return finished.stdout.decode("utf-8", "replace")


def changed(porcelain_text: str, paths: list[str]) -> list[str]:
    """The porcelain lines naming one of `paths`, relative to the repository root.

    A line names one changed path, and a rename names two: the one that left and the one that
    arrived. Either is a change to a file a run rewrites, so a line matching either end is answered
    with. A path no line names is not changed.
    """
    return [
        line
        for line in _lines(porcelain_text)
        if any(path in paths for path in _named_paths(line))
    ]


def _named_paths(line: str) -> list[str]:
    """The paths one porcelain line names, without its status and without git's quoting."""
    # Porcelain writes `XY path`; the path starts at the third byte. A blank line has none.
    rest = line[3:]

    if not rest:
        return []

    return [path.strip().strip('"') for path in rest.strip().split(" -> ")]


def _lines(text: str) -> list[str]:
    if not text:
        return []

    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()

    return [part[:-1] if part.endswith("\r") else part for part in parts]
