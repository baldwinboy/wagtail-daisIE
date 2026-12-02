"""Sparse storage for declarative struct blocks.

``StructBlock.to_python`` fills every missing child with its default, so a
block that has never been designed still has a fully populated Python value.
Wagtail's ``StructBlock.get_prep_value`` then writes every one of those keys
back to the JSON column. For this package's design composites that means each
block stores hundreds of bytes of ``""``, ``null`` and ``[]`` values, and every
revision repeats them.

:class:`SparseStructValueMixin` persists only the values that differ from their
default. Runtime is unchanged: loading the stored JSON goes through
``to_python`` again, which restores every omitted value, so the admin form, the
API representation, search content and the CSS builders all see the same
complete value as before.

Some children are deliberately kept even when they equal their default:

* ``StructBlock`` children keep the stored structure complete, so nested
  structs hydrate recursively. A missing struct child would be replaced with
  an empty ``StructValue`` by ``to_python`` and the admin form would lose
  non-empty defaults such as ``show_when=True`` or ``layout="column"``.
* ``ListBlock``/``StreamBlock`` children with a non-empty default keep their
  generated item ids stable. An implicit ``ListBlock`` default contains one
  default item; dropping it would generate a fresh id on every load.
* Fields with a callable default are stored, because the default can change
  between evaluations and omitting the value would replace it on load.
"""

from __future__ import annotations

from collections.abc import Mapping

from wagtail import blocks


class SparseStructValueMixin:
    """Serialise a ``StructBlock`` value without its default-valued fields."""

    def get_prep_value(self, value: Mapping) -> dict:
        prepared: dict = {}
        for name, child in self.child_blocks.items():
            child_value = value[name] if name in value else child.get_default()

            if callable(getattr(child.meta, "default", None)):
                # A callable default can change between evaluations; omitting
                # the value would replace it with a fresh default on load.
                prepared[name] = child.get_prep_value(child_value)
                continue

            if isinstance(child, blocks.StructBlock):
                prepared[name] = child.get_prep_value(child_value)
                continue

            if isinstance(child, (blocks.ListBlock, blocks.StreamBlock)):
                if child_value or child.get_default():
                    prepared[name] = child.get_prep_value(child_value)
                continue

            default = child.get_default()
            default_value = None if default is None else child.get_prep_value(default)
            child_prepared = child.get_prep_value(child_value)
            if child_prepared != default_value:
                prepared[name] = child_prepared
        return prepared
