"""The checks, run from the repository root:

    python -m unittest discover -s Develop/Changelog/test -t Develop

`-t Develop` puts the package's own directory first, so the modules under test are imported as
`Changelog`, the way `python Develop/Changelog` imports them.
"""
