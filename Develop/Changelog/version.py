"""The version a manifest is set to, checked before it is written.

What goes into the manifest is the same string that names the changelog's section, so it has to be
one line and one token before anything is touched. NuGet accepts a SemVer 2.0 version, which is the
same three numbers and the optional pre-release and build suffixes, and what cannot be stated in
the manifest is refused.
"""

from . import errors


def parse(value: str) -> str:
    """`value` as the version this program writes, or a `Failure` saying why it will not."""

    def refuse(reason: str) -> errors.Failure:
        return errors.invalid_version(value, reason)

    if not value:
        raise refuse("it is empty")

    if any(character.isspace() or character in "\"'\\" for character in value):
        raise refuse("it has whitespace, a quote or a backslash")

    cuts = [index for index in (value.find("-"), value.find("+")) if index >= 0]
    if cuts:
        cut = min(cuts)
        core, suffix = value[:cut], value[cut + 1 :]
    else:
        core, suffix = value, ""

    parts = core.split(".")
    if len(parts) != 3:
        raise refuse("it is not MAJOR.MINOR.PATCH")

    for part in parts:
        if not part or not part.isdigit() or not part.isascii():
            raise refuse("a component is not a number")

        if len(part) > 1 and part.startswith("0"):
            raise refuse("a component has a leading zero")

    if "-" in value or "+" in value:
        if not suffix:
            raise refuse("it has a separator but no suffix")

        if not all(
            byte.isalnum() and byte.isascii() or byte in ".-+" for byte in suffix
        ):
            raise refuse("its suffix has a character a version cannot carry")

    return value
