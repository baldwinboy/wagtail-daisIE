import re

from dataclasses import dataclass


PREFIX_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:[-_.][a-z0-9]+)*$")


class IconValueError(ValueError):
    """Raised when an icon identifier is malformed."""


@dataclass(frozen=True)
class IconValue:
    prefix: str
    name: str

    def __str__(self):
        return f"{self.prefix}:{self.name}"


def split_icon(value):
    """Split a stored icon value into ``(prefix, name)``.

    Returns ``(None, None)`` for empty or malformed input.
    """
    if value is None:
        return None, None
    value = str(value).strip()
    if not value or ":" not in value:
        return None, None
    prefix, _, name = value.partition(":")
    return prefix.strip(), name.strip()


def validate_icon(value):
    """Validate a universal icon value, returning an :class:`IconValue`."""
    prefix, name = split_icon(value)
    if not prefix or not name:
        raise IconValueError(f"Invalid icon value: {value!r}")
    if not PREFIX_PATTERN.match(prefix):
        raise IconValueError(f"Invalid icon prefix: {prefix!r}")
    if not NAME_PATTERN.match(name):
        raise IconValueError(f"Invalid icon name: {name!r}")
    return IconValue(prefix, name)
