"""Where the editor works: the repository root, and the files it reads and writes there.

The root is the repository's, not the nearest project's: a command run from inside `Develop/Changelog`
must still set the version of the tree it belongs to. `git` answers where the repository starts;
the manifest at that root is then checked for the version element.
"""

import os
import subprocess

from . import errors, manifest

# The detailed changelog: the file a person writes and `CHANGELOG.md` is generated from.
DETAILS = "Develop/CHANGELOG-DETAILS.md"

# The generated summary of the details, at the repository root.
CHANGELOG = "CHANGELOG.md"

# The draft a person fills in before `write`.
DRAFT = "__CHANGELOG_DRAFT.md"

# The copy of the summary taken before a rewrite.
BACKUP = "__CHANGELOG_BACKUP.md"

# The summary a rewrite is assembled in before it replaces the file.
REWRITE = "__CHANGELOG_REWRITE.md"

# The copy of the details taken before a rewrite.
DETAILS_BACKUP = "__CHANGELOG_DETAILS_BACKUP.md"

# The details a rewrite is assembled in before it replaces the file.
DETAILS_REWRITE = "__CHANGELOG_DETAILS_REWRITE.md"

# The manifest the version is stated in, relative to the repository root. The contract's version is
# the one a plugin is built against, so it is the version of the whole repository.
MANIFEST = "Plinth.Contract/Plinth.Contract.csproj"

# The manifest a version is assembled in before it replaces the manifest.
MANIFEST_TEMP = "__Plinth.Contract.csproj.tmp"


class Workspace:
    """The repository a run works on."""

    def __init__(self, root: str) -> None:
        self._root = root

    @staticmethod
    def discover() -> "Workspace":
        """The repository the program was started in."""
        cwd = os.getcwd()
        root = _git_root(cwd)

        if root is None:
            raise errors.not_repository()

        path = os.path.join(root, MANIFEST)

        try:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        except OSError as error:
            raise errors.io(
                "reading the workspace manifest", f"{path}: {error}"
            ) from error

        if manifest.version(path, text) is None:
            raise errors.no_version_in_manifest(path)

        return Workspace(root)

    @property
    def root(self) -> str:
        return self._root

    def path(self, relative: str) -> str:
        return os.path.join(self._root, relative)

    @property
    def manifest_path(self) -> str:
        return self.path(MANIFEST)

    @property
    def changelog(self) -> str:
        return self.path(CHANGELOG)

    @property
    def details(self) -> str:
        return self.path(DETAILS)

    @property
    def draft(self) -> str:
        return self.path(DRAFT)

    @property
    def backup(self) -> str:
        return self.path(BACKUP)

    @property
    def rewrite(self) -> str:
        return self.path(REWRITE)

    @property
    def details_backup(self) -> str:
        return self.path(DETAILS_BACKUP)

    @property
    def details_rewrite(self) -> str:
        return self.path(DETAILS_REWRITE)

    @property
    def manifest_temp(self) -> str:
        return self.path(MANIFEST_TEMP)

    def version(self) -> str:
        """The version the manifest states."""
        path = self.manifest_path

        try:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        except OSError as error:
            raise errors.io(
                "reading the workspace manifest", f"{path}: {error}"
            ) from error

        stated = manifest.version(path, text)

        if stated is None:
            raise errors.no_version_in_manifest(path)

        return stated


def _git_root(directory: str) -> str | None:
    """The root of the git repository `directory` sits in, or nothing."""
    try:
        finished = subprocess.run(
            ["git", "-C", directory, "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=False,
        )
    except OSError as error:
        raise errors.tool("git", str(error)) from error

    if finished.returncode != 0:
        return None

    root = finished.stdout.decode("utf-8", "replace").strip()

    return root or None
