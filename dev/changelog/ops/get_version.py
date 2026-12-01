"""`get-version`: the manifest version, on stdout.

A tree with no version is not a failure: nothing is printed, and the status is `EC_NO_VERSION` so a
script can tell "there is none" from "the command went wrong".
"""

from .. import errors, manifest
from ..errors import EC_NO_VERSION
from ..paths import Workspace
from . import refuse_unmatched


def run(args: list[str], allow_dirty: bool) -> int:
    """Prints the version, or exits with `EC_NO_VERSION` when there is none."""
    refuse_unmatched(args, "get-version")

    try:
        workspace = Workspace.discover()
    except errors.Failure as failure:
        if failure.kind in ("not-repository", "no-version"):
            return EC_NO_VERSION

        raise

    path = workspace.manifest_path

    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        raise errors.io("reading the workspace manifest", f"{path}: {error}") from error

    stated = manifest.version(path, text)

    if stated is None:
        return EC_NO_VERSION

    print(stated)

    return 0
