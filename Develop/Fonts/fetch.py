"""Fetches the face the programs are drawn in, at the pinned Noto Sans commit.

The files are not carried by the repository, so a machine that builds it fetches them first. The
commit rather than a branch: a branch is a moving answer, and what every program is drawn in has to
be one face.

Run from anywhere: the paths are the ones beside this file, not the ones of the working directory.
"""

import sys
import urllib.error
import urllib.request
from pathlib import Path

# The commit every file is fetched from.
COMMIT = "ffebf8c1ee449e544955a7e813c54f9b73848eac"

# Where the set comes from.
RAW = "https://raw.githubusercontent.com/notofonts/noto-fonts"

# Where the set is kept, from the root of the tree.
FOLDER = Path("THIRD_PARTY") / "Fonts" / "NotoSans"

# The weights the look sets words in, and the italics a log or an editor may ask for.
FONTS = (
    "NotoSans-Regular.ttf",
    "NotoSans-Italic.ttf",
    "NotoSans-SemiBold.ttf",
    "NotoSans-Bold.ttf",
    "NotoSans-ExtraBold.ttf",
    "NotoSans-BoldItalic.ttf",
)

# The license the set is distributed under.
LICENSE = "LICENSE"

# The file the commit the set was fetched at is recorded in.
STAMP = "COMMIT"


def main() -> int:
    """Fetches what is missing, and says nothing at all when there was nothing to fetch."""
    root = Path(__file__).resolve().parents[2]
    folder = root / FOLDER

    if settled(folder):
        return 0

    folder.mkdir(parents=True, exist_ok=True)

    wanted = [(file, f"{RAW}/{COMMIT}/hinted/ttf/NotoSans/{file}") for file in FONTS]
    wanted.append((LICENSE, f"{RAW}/{COMMIT}/{LICENSE}"))

    try:
        for name, url in wanted:
            fetch(url, folder / name)
    except (urllib.error.URLError, OSError) as error:
        print(f"the Noto Sans set could not be fetched: {error}", file=sys.stderr)

        return 1

    (folder / STAMP).write_text(COMMIT, encoding="utf-8")

    print(f"fetched the Noto Sans set into {folder}")

    return 0


def settled(folder: Path) -> bool:
    """Whether the folder holds the pinned set already."""
    stamp = folder / STAMP

    if not stamp.is_file() or stamp.read_text(encoding="utf-8").strip() != COMMIT:
        return False

    return all((folder / file).is_file() for file in FONTS + (LICENSE,))


def fetch(url: str, target: Path) -> None:
    """Writes what `url` answers into `target`."""
    with urllib.request.urlopen(url) as answer:
        target.write_bytes(answer.read())


if __name__ == "__main__":
    sys.exit(main())
