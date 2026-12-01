"""The one failure type a command reports, and the status it stands for.

Every failure carries the status the program exits with: that is the whole of what a command is
worth to whatever asked for it, so a caller branches on one number however it reached the command.
The one status that is not a failure is `EC_NO_VERSION`, which `get-version` sets without raising.
"""

EC_NO_VERSION = 10

# How a person runs this program. Every message that names a command names this, so the words a
# reader is told to run are the ones this repository has rather than the ones the tool once had.
PROGRAM = "python dev/changelog/changelog.py"


class Failure(Exception):
    """What a command raises when it cannot do its work.

    `kind` names the few failures `get-version` reads as an answer rather than as a mistake: a tree
    that is not a repository or states no version has answered that it has none.
    """

    def __init__(self, message: str, exit_code: int = 1, kind: str = "failure") -> None:
        super().__init__(message)
        self.message = message
        self.exit_code = exit_code
        self.kind = kind


def not_repository() -> Failure:
    return Failure("not inside a git repository", kind="not-repository")


def no_version_in_manifest(path: str) -> Failure:
    return Failure(
        f"{path}: the manifest states no `<Version>` element", kind="no-version"
    )


def manifest(path: str, detail: str) -> Failure:
    return Failure(f"{path}: {detail}")


def io(doing: str, detail: str) -> Failure:
    return Failure(f"{doing}: {detail}")


def tool(program: str, detail: str) -> Failure:
    return Failure(f"{program} could not be started: {detail}")


def status(program: str, code: int) -> Failure:
    return Failure(f"{program} failed with exit code {code}", exit_code=code)


def dirty_rewrite(detail: str) -> Failure:
    return Failure(
        "a file this run rewrites has changes in it:\n"
        f"{detail}\n"
        "commit or stash them, or pass --allow-dirty"
    )


def draft(path: str, detail: str) -> Failure:
    return Failure(f"{path}: {detail}")


def invalid_version(value: str, reason: str) -> Failure:
    return Failure(f"`{value}` is not a version: {reason}")


def invalid_category(value: str) -> Failure:
    return Failure(
        f"`{value}` is not a category: use bugfix, optimized, feature, or refactor"
    )


def invalid_scope(value: str) -> Failure:
    return Failure(
        f"`{value}` is not a scope: a scope is one word without brackets, backticks or spaces"
    )


def archived(version: str) -> Failure:
    return Failure(
        f"`{version}` is already archived and cannot be written to; set the next version "
        f"with `{PROGRAM} set-version <VERSION>`"
    )


def details_missing(path: str) -> Failure:
    return Failure(
        f"{path}: the changelog details are missing; restore the file before rendering the summary"
    )


def stale_unreleased(stale: str, current: str) -> Failure:
    return Failure(
        f"`dev/CHANGELOG-DETAILS.md` still has `{stale}` unreleased, but the manifest is at "
        f"`{current}`; run `{PROGRAM} archive` to seal it, then write again"
    )


def no_unreleased() -> Failure:
    return Failure(
        "`dev/CHANGELOG-DETAILS.md` has no `(Unreleased)` section to archive"
    )


def version_not_named() -> Failure:
    return Failure(f"set-version needs a version: `{PROGRAM} set-version <VERSION>`")


def unknown_argument(command: str, words: list[str]) -> Failure:
    return Failure(f"{command} does not take {' '.join(words)}; see `{PROGRAM} --help`")
