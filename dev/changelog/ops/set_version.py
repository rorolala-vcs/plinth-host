"""`set-version`: the manifest version.

The version is written into the `<Version>` element of `Plinth.Contract/Plinth.Contract.csproj`,
which is the version a plugin is built against. The file is written beside itself and renamed over
the original, so a failure leaves no half-written manifest.
"""

import os
import sys

from .. import errors, manifest
from ..paths import MANIFEST, Workspace
from ..version import parse
from . import ensure_unmodified, refuse_unmatched


def run(args: list[str], allow_dirty: bool) -> int:
    """Sets the version the repository states."""
    version = _named(args)

    workspace = Workspace.discover()
    ensure_unmodified(workspace, allow_dirty, [MANIFEST])

    path = workspace.manifest_path

    try:
        with open(path, encoding="utf-8") as handle:
            original = handle.read()
    except OSError as error:
        raise errors.io("reading the workspace manifest", f"{path}: {error}") from error

    updated = manifest.set_version(path, original, version)

    _write_manifest(workspace, updated)

    print(f"version = {version}", file=sys.stderr)

    return 0


def _named(args: list[str]) -> str:
    """The version a run named, already checked."""
    if not args:
        raise errors.version_not_named()

    if len(args) > 1:
        raise errors.unknown_argument("set-version", list(args[1:]))

    return parse(args[0])


def _write_manifest(workspace: Workspace, contents: str) -> None:
    """Writes the manifest through a file beside it, so a failure leaves no half-written manifest."""
    temp = workspace.manifest_temp

    try:
        with open(temp, "w", encoding="utf-8", newline="") as handle:
            handle.write(contents)
    except OSError as error:
        raise errors.io("writing the manifest draft", f"{temp}: {error}") from error

    try:
        os.replace(temp, workspace.manifest_path)
    except OSError as error:
        try:
            os.remove(temp)
        except OSError:
            pass

        raise errors.io(
            "replacing the manifest", f"{temp} -> {workspace.manifest_path}: {error}"
        ) from error
