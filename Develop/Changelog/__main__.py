"""`python Develop/Changelog`: run the editor from the repository root.

The package is imported by its directory name, which is why the directory holding it is put on the
path first: `python Develop/Changelog` runs this file from inside the repository, and the modules beside
it are reached as a package rather than as loose files.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from Changelog.main import main  # noqa: E402 - after the path the import needs

if __name__ == "__main__":
    sys.exit(main())
