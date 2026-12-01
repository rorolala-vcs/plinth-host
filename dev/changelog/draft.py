"""The draft a person fills in before `write`.

A draft is front matter and a body: the front matter says what the entry is, and the body is what
it will carry under its title. The four fields it states are read here, and a field this program
does not know is refused rather than ignored, so a misspelled one is not silently dropped.
"""

from . import errors
from .document import Entry, from_draft

# The fields the front matter may state, and nothing else.
FIELDS = ("summary", "category", "scope", "breaking")


def read(path: str) -> tuple[str, Entry]:
    """Reads the draft at `path` as the category and entry `write` merges."""
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        raise errors.io("reading the draft", f"{path}: {error}") from error

    if text.startswith("\ufeff"):
        text = text[1:]

    front, body = split(path, text)
    fields = parse_front(path, front)

    summary = " ".join(fields.get("summary", "").split())

    if not summary:
        raise errors.draft(path, "`summary` is empty; write what changed in one line")

    if "category" not in fields:
        raise errors.draft(path, "`category` is missing")

    category = from_draft(fields["category"])

    scope = fields.get("scope", [])
    scopes = [one.strip() for one in ([scope] if isinstance(scope, str) else scope)]

    for one in scopes:
        validate_scope(one)

    return category, Entry(
        breaking=fields.get("breaking", False),
        scopes=scopes,
        summary=summary,
        body=[line.rstrip() for line in lines(body.strip())],
    )


def split(path: str, text: str) -> tuple[str, str]:
    """The front matter and the body of `text`."""
    source = lines(text)
    first = source[0].strip() if source else ""

    if first != "---":
        raise errors.draft(path, "the draft must start with a `---` front matter line")

    front: list[str] = []
    body: list[str] = []
    in_front = True

    for line in source[1:]:
        if in_front:
            if line.strip() == "---":
                in_front = False
                continue

            front.append(line)
        else:
            body.append(line)

    if in_front:
        raise errors.draft(
            path, "the draft's front matter is not closed by a `---` line"
        )

    return "\n".join(front) + "\n", "\n".join(body) + "\n"


def parse_front(path: str, front: str) -> dict:
    """The fields the front matter states."""
    fields: dict = {}
    source = lines(front)
    index = 0

    while index < len(source):
        line = source[index]

        if not line.strip() or line.strip().startswith("#"):
            index += 1
            continue

        if line[:1].isspace():
            raise errors.draft(path, f"unexpected indentation in `{line.strip()}`")

        key, separator, rest = line.partition(":")

        if not separator:
            raise errors.draft(path, f"`{line.strip()}` is not a `field: value` line")

        key = key.strip()

        if key not in FIELDS:
            raise errors.draft(path, f"unknown field `{key}`")

        if key in fields:
            raise errors.draft(path, f"`{key}` is stated twice")

        rest = rest.strip()
        index += 1

        if not rest:
            value, index = _block(source, index, key, path)
        elif rest.startswith("["):
            value, index = _flow_list(source, index - 1, path)
        elif rest[0] in "\"'":
            value = _quoted(path, rest)
        else:
            value, index = _plain(source, index, rest)

        if key == "breaking" and not isinstance(value, bool):
            if isinstance(value, str) and value.lower() in ("true", "false"):
                value = value.lower() == "true"
            else:
                raise errors.draft(path, "`breaking` is not true or false")

        fields[key] = value

    return fields


def _block(source: list[str], index: int, key: str, path: str) -> tuple:
    """The value a field states on the lines under it: a sequence, or nothing."""
    items = []
    seen_any = False

    while index < len(source):
        line = source[index]

        if not line.strip() or line.strip().startswith("#"):
            index += 1
            continue

        if not line[:1].isspace():
            break

        seen_any = True
        stripped = line.strip()

        if not stripped.startswith("- "):
            raise errors.draft(
                path, f"`{key}` holds a value this program does not read"
            )

        items.append(_scalar(path, stripped[2:].strip()))
        index += 1

    if key == "scope":
        return items, index

    if not seen_any:
        return None, index

    raise errors.draft(path, f"`{key}` holds a value this program does not read")


def _flow_list(source: list[str], index: int, path: str) -> tuple[list, int]:
    """The list a `[a, b]` value states."""
    text = source[index].partition(":")[2].strip()
    consumed = index + 1

    while not _closed(text):
        if consumed >= len(source):
            raise errors.draft(path, "a `[` list is not closed by a `]`")

        text += " " + source[consumed].strip()
        consumed += 1

    inner = text[1 : text.rfind("]")].strip()

    if not inner:
        return [], consumed

    return [_scalar(path, item.strip()) for item in _split_items(inner)], consumed


def _plain(source: list[str], index: int, rest: str) -> tuple[str, int]:
    """A plain value, with the folded lines under it and without a trailing comment."""
    words = [_strip_comment(rest)]

    while index < len(source):
        line = source[index]

        if not line.strip():
            break

        if not line[:1].isspace():
            break

        words.append(_strip_comment(line.strip()))
        index += 1

    return " ".join(word for word in words if word), index


def _split_items(inner: str) -> list[str]:
    """The items of a flow list, split at the commas outside quotes."""
    items = []
    current = ""
    quote = None

    for character in inner:
        if quote is not None:
            current += character

            if character == quote:
                quote = None
        elif character in "\"'":
            quote = character
            current += character
        elif character == ",":
            items.append(current)
            current = ""
        else:
            current += character

    items.append(current)

    return items


def _closed(text: str) -> bool:
    """Whether a flow list has its closing bracket."""
    return text.rstrip().endswith("]")


def _strip_comment(text: str) -> str:
    """`text` without a ` #` comment at its end."""
    marker = text.find(" #")

    return (text if marker < 0 else text[:marker]).strip()


def _scalar(path: str, text: str) -> str:
    """One item of a list, read as a string."""
    text = _strip_comment(text)

    if text.startswith(('"', "'")):
        return _quoted(path, text)

    return text


def _quoted(path: str, text: str) -> str:
    """A quoted value, without its quotes."""
    quote = text[0]
    value = ""
    index = 1

    while index < len(text):
        character = text[index]

        if character == quote:
            if quote == "'" and text[index + 1 : index + 2] == "'":
                value += "'"
                index += 2
                continue

            return value

        if character == "\\" and quote == '"' and index + 1 < len(text):
            following = text[index + 1]
            value += {
                "n": "\n",
                "t": "\t",
                "\\": "\\",
                '"': '"',
            }.get(following, following)
            index += 2
            continue

        value += character
        index += 1

    raise errors.draft(path, "a quoted value is not closed")


def validate_scope(scope: str) -> None:
    """Whether `scope` can be written into an entry title."""
    if not scope or any(
        character in "[]`" or character.isspace() for character in scope
    ):
        raise errors.invalid_scope(scope)


def lines(text: str) -> list[str]:
    """`text` split the way Rust's `lines()` splits it: on newlines, without the last empty one."""
    if not text:
        return []

    parts = text.split("\n")

    if parts and parts[-1] == "":
        parts.pop()

    return [part[:-1] if part.endswith("\r") else part for part in parts]
