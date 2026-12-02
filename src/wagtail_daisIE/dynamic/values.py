"""Normalisation helpers for dynamic values.

Placeholders, template filters and data blocks all need the same empty-value
semantics: ``None``, empty managers, empty querysets and empty sequences render
as an empty string rather than a model-manager representation.
"""

from __future__ import annotations

from django.db.models import Manager, QuerySet
from django.utils.safestring import SafeData


def iter_values(value):
    """Return a list for managers, querysets and sequence values.

    Managers and querysets are materialised through ``.all()``. Arbitrary
    callables are not invoked.
    """
    if value is None:
        return []
    if isinstance(value, (Manager, QuerySet)) or callable(getattr(value, "all", None)):
        return list(value.all())
    if isinstance(value, (list, tuple)):
        return list(value)
    if isinstance(value, (set, frozenset)):
        return sorted(value, key=str)
    return [value]


def normalize_text_value(value):
    """Return a readable, consistently empty-aware string.

    ``None`` and empty managers/querysets/sequences become ``""``. Non-empty
    managers and querysets are joined into a readable comma-separated value.
    Safe strings are returned unchanged so ``|safe`` behaviour is preserved.
    """
    if value is None:
        return ""
    if isinstance(value, SafeData):
        return value
    values = iter_values(value)
    if not values:
        return ""
    if len(values) == 1 and not isinstance(
        value, (Manager, QuerySet, list, tuple, set, frozenset)
    ):
        return str(values[0])
    return ", ".join(str(item) for item in values)


def stream_value(value, default=None):
    """Return the first item's mapping from a StreamValue, else ``default``.

    Only bound stream values are accepted; a plain dict or a raw
    ``(type, value)`` pair is not a documented shape.
    """
    if not value:
        return default
    try:
        first = value[0]
    except (IndexError, KeyError, TypeError):
        return default
    first = getattr(first, "value", first)
    return first if isinstance(first, dict) else default


def normalize_options(raw):
    """Return ``[{"value", "label"}]`` from scalars, pairs or mappings."""
    options = []
    for item in raw or []:
        if isinstance(item, dict):
            value = item.get("value")
            label = item.get("label", value)
        elif isinstance(item, (list, tuple)) and len(item) == 2:
            value, label = item
        else:
            value = label = item
        options.append({"value": value, "label": label})
    return options


__all__ = [
    "iter_values",
    "normalize_options",
    "normalize_text_value",
    "stream_value",
]
