"""The command line: the words a run names, and the status it ends with.

A run names one command and, for `set-version`, one version. `--allow-dirty` is picked out of the
whole argument list before any command sees its words, so a command that rewrites a file reads the
answer rather than parsing the flag again.
"""

import sys
from pathlib import Path

from .errors import Failure
from .ops import COMMANDS

# The status of a run that named no command: it asked for nothing, so the help is shown.
EC_NOTHING_NAMED = 1

# The status of a run that named a command this program does not have.
EC_UNKNOWN_COMMAND = 2

# The help page, beside this file: the words a person reads are a file a person can edit.
HELP = Path(__file__).with_name("help.txt")


def main(argv: list[str] | None = None) -> int:
    """Runs one command, and answers the status the run ends with."""
    words = list(sys.argv[1:] if argv is None else argv)
    allow_dirty = False

    remaining = []
    for word in words:
        if word == "--allow-dirty":
            allow_dirty = True
        else:
            remaining.append(word)

    words = remaining

    if not words:
        print(HELP.read_text(encoding="utf-8").rstrip("\n"))

        return EC_NOTHING_NAMED

    if words[0] in ("--help", "-h"):
        print(HELP.read_text(encoding="utf-8").rstrip("\n"))

        return 0

    command = COMMANDS.get(words[0])

    if command is None:
        print(f"no such command: {' '.join(words)}")

        return EC_UNKNOWN_COMMAND

    try:
        return command(words[1:], allow_dirty)
    except Failure as failure:
        print(failure.message, file=sys.stderr)

        return failure.exit_code
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
