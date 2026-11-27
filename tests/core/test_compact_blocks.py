"""Guards for compact (registry-key) block serialization in migrations.

Wagtail freezes declarative blocks into ``block_lookup``; the package's bases
serialise them as stable registry keys instead (see
``wagtail_daisIE.base_blocks.compact``). Two guards keep that from regressing:
every model StreamField must round-trip through its deconstruction, and every
key already written into the shipped migrations must still resolve.
"""

import re

from pathlib import Path
from unittest import mock

import pytest

from django.apps import apps
from wagtail.fields import StreamField


pytestmark = pytest.mark.django_db


def _stream_fields():
    for model in apps.get_models():
        for field in model._meta.get_fields():
            if isinstance(field, StreamField):
                yield model, field


def test_streamfield_migration_round_trip():
    from wagtail_daisIE.blockref import get_block
    from wagtail_daisIE.blocks.content import CONTENT_BLOCK

    checked = 0
    for _model, field in _stream_fields():
        checked += 1
        _name, _path, args, kwargs = field.deconstruct()
        rebuilt = StreamField(*args, **kwargs)
        assert rebuilt.deconstruct()[3]["block_lookup"] == kwargs["block_lookup"]
    assert checked

    _name, _path, _args, kwargs = StreamField(CONTENT_BLOCK(), blank=True).deconstruct()
    lookup = kwargs["block_lookup"]
    paths = {entry[0] for entry in lookup.values()}
    assert "wagtail.blocks.StructBlock" not in paths
    assert "wagtail.blocks.StreamBlock" not in paths
    for entry in lookup.values():
        if entry[0].endswith("RegisteredBlock"):
            assert get_block(entry[1][0]) is not None


def test_shipped_migration_block_keys_resolve():
    from wagtail_daisIE.blockref import get_block

    root = Path(__file__).resolve().parents[2] / "src" / "wagtail_daisIE"
    pattern = re.compile(r"RegisteredBlock',\s*\[([^\]]+)\]")
    found = 0
    for path in root.rglob("migrations/*.py"):
        for raw in pattern.findall(path.read_text()):
            for key in re.findall(r"['\"]([^'\"]+)['\"]", raw):
                found += 1
                assert get_block(key) is not None, f"{path}: {key}"
    assert found


def test_layout_palette_deconstructs_compactly():
    from wagtail.blocks.definition_lookup import BlockDefinitionLookupBuilder

    from wagtail_daisIE.blocks.stream import LayoutStreamBlock

    lookup = BlockDefinitionLookupBuilder()
    path, _args, _kwargs = LayoutStreamBlock().deconstruct_with_lookup(lookup)

    assert path == "wagtail_daisIE.blockref.RegisteredBlock"
    assert lookup.get_lookup_as_dict() == {}


def test_container_streamfield_does_not_expand_the_palette():
    from wagtail.fields import StreamField

    from wagtail_daisIE.blocks.layout import RowBlock

    field = StreamField([("row", RowBlock())], blank=True)
    lookup = field.deconstruct()[3]["block_lookup"]
    paths = {entry[0] for entry in lookup.values()}

    assert paths
    assert all(path.endswith("RegisteredBlock") for path in paths)
    assert "wagtail.blocks.StructBlock" not in paths
    assert "wagtail.blocks.StreamBlock" not in paths


def test_tab_palette_deconstructs_compactly():
    from wagtail.blocks.definition_lookup import BlockDefinitionLookupBuilder

    from wagtail_daisIE.blocks.stream import TabContentStreamBlock

    lookup = BlockDefinitionLookupBuilder()
    path, _args, _kwargs = TabContentStreamBlock().deconstruct_with_lookup(lookup)
    assert path == "wagtail_daisIE.blockref.RegisteredBlock"
    assert lookup.get_lookup_as_dict() == {}


def test_block_check_is_memoised_per_instance():
    """``check()`` must validate each shared instance once, not once per path.

    Wagtail's container ``check()`` implementations recurse through
    ``child_blocks`` without memoisation. The palette shares leaf instances
    across hundreds of parents, so an unmemoised walk visits millions of nodes
    and effectively hangs ``manage.py check``/``makemigrations``.
    """
    from wagtail_daisIE.base_blocks import compact
    from wagtail_daisIE.blocks.content import ContentBlock

    root = ContentBlock()

    expanded: dict[int, int] = {}
    entry_calls = 0
    original_check = compact.CompactBlockMixin.check

    def counting_check(self, **kwargs):
        nonlocal entry_calls
        entry_calls += 1
        cache = compact._CHECK_CACHE.get()
        key = (id(self), id(kwargs.get("field")))
        if not (cache is not None and key in cache):
            expanded[id(self)] = expanded.get(id(self), 0) + 1
        return original_check(self, **kwargs)

    with mock.patch.object(compact.CompactBlockMixin, "check", counting_check):
        root.check()

    # Shared instances are re-asked many times...
    assert entry_calls > len(expanded)
    # ...but each is expanded at most once per walk.
    assert max(expanded.values()) == 1
    # The cache never outlives the walk, so stale ``id()`` reuse is impossible.
    assert compact._CHECK_CACHE.get() is None


def _palette_subclasses(cls):
    for sub in cls.__subclasses__():
        yield sub
        yield from _palette_subclasses(sub)


def test_every_palette_resolves_children_and_deconstructs_compactly():
    from wagtail_daisIE.blocks.stream import PaletteStreamBlock

    checked = 0
    for cls in _palette_subclasses(PaletteStreamBlock):
        if cls.palette == "":
            continue
        block = cls()
        assert block.child_blocks, cls
        assert block.deconstruct()[0] == "wagtail_daisIE.blockref.RegisteredBlock"
        checked += 1
    assert checked


def test_empty_palette_raises():
    from django.core.exceptions import ImproperlyConfigured

    from wagtail_daisIE.blocks.stream import PaletteStreamBlock

    class _EmptyPaletteStreamBlock(PaletteStreamBlock):
        palette = ""

        class Meta:
            abstract = False

    with pytest.raises(ImproperlyConfigured):
        _ = _EmptyPaletteStreamBlock().child_blocks
