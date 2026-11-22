"""Guards for sparse struct storage.

``SparseStructValueMixin`` omits default-valued fields from the JSON column but
``to_python`` restores them, so the admin, API, search and rendering paths must
all see the same value as before. These tests round-trip representative blocks
through the encoder and compare every handler output.
"""

from collections.abc import Iterator

import pytest

from django.apps import apps
from wagtail import blocks
from wagtail.fields import StreamField

from wagtail_daisIE.base_blocks.css import (
    build_background_style,
    build_design_css,
)
from wagtail_daisIE.base_blocks.design import (
    MainDesignBlock,
    MenuItemDesignBlock,
    PageDesignBlock,
)
from wagtail_daisIE.base_blocks.field_layout import (
    FieldGroupLayoutBlock,
    FieldOptionLayoutBlock,
    build_field_layout_context,
    build_field_option_context,
)
from wagtail_daisIE.base_blocks.mjml import build_design_style
from wagtail_daisIE.blocks.cards import CardBlock
from wagtail_daisIE.blocks.inline import InlineTextBlock
from wagtail_daisIE.blocks.link import ButtonBlock
from wagtail_daisIE.blocks.media import ImageBlock
from wagtail_daisIE.blocks.table import TableBlock
from wagtail_daisIE.notifications.email_blocks.leaves import (
    EmailButtonBlock,
    EmailTextBlock,
)


CONTEXT_KEYS = ("block_css", "block_style", "cell_css", "header_cell_css", "has_scroll")

HANDLER_CASES = [
    (
        InlineTextBlock(),
        {
            "text": "Hello",
            "design": {
                "typography": {
                    "text_color": "text-primary",
                    "font_size": "text-lg",
                },
                "padding": {"all_padding": "4"},
                "size": {"width": {"width": "full"}},
            },
            "responsive": [{"breakpoint": "md", "value": "p-8"}],
            "audience": {"audience": ["members"]},
            "visibility": {
                "switch_key": "demo",
                "show_when": False,
                "condition": {"operator": "is_true"},
            },
        },
    ),
    (
        ButtonBlock(),
        {
            "text": "Go",
            "destination": [{"type": "url", "value": {"url": "/x"}}],
            "design": {
                "button_appearance": {
                    "normal": {"color": "btn-primary", "size": "btn-lg"},
                    "hover": {"color": "btn-secondary"},
                },
                "padding": {"all_padding": "2"},
            },
            "audience": {},
            "responsive": [],
            "visibility": {},
        },
    ),
    (
        ImageBlock(),
        {
            "image": None,
            "design": {
                "size": {
                    "size": "size-64",
                    "width": {"max_width": "max-w-sm"},
                },
                "background": [
                    {
                        "type": "layer",
                        "value": {"layer_type": "solid", "color": "bg-base-200"},
                    }
                ],
            },
            "audience": {},
            "responsive": [],
            "visibility": {},
        },
    ),
    (
        TableBlock(),
        {
            "design": {
                "table_appearance": {
                    "table_size": "table-lg",
                    "table_border_spacing": {"all_spacing": 2},
                    "table_zebra_rows": True,
                }
            },
            "cell_design": {"typography": {"text_color": "text-secondary"}},
            "header_cell_design": {"typography": {"font_weight": "font-bold"}},
            "audience": {},
            "responsive": [],
            "visibility": {},
        },
    ),
    (
        CardBlock(),
        {
            "content": [
                {
                    "type": "text",
                    "value": {
                        "text": "Hi",
                        "design": {},
                        "audience": {},
                        "responsive": [],
                        "visibility": {},
                    },
                }
            ],
            "design": {"box": {"shadow": "shadow-lg"}},
            "audience": {},
            "responsive": [],
            "visibility": {},
        },
    ),
    (
        EmailTextBlock(),
        {
            "text": "Hello email",
            "design": {
                "typography": {"text_color": "text-primary"},
                "padding": {"all_padding": "3"},
            },
            "audience": {},
            "responsive": [],
        },
    ),
    (
        EmailButtonBlock(),
        {
            "text": "Buy",
            "destination": [{"type": "url", "value": {"url": "/buy"}}],
            "design": {"button_appearance": {"normal": {"color": "btn-primary"}}},
            "audience": {},
            "responsive": [],
        },
    ),
]

DESIGN_CASES = [
    (
        PageDesignBlock(),
        {
            "container": {
                "padding": {"all_padding": "8"},
                "size": {"width": {"width": "full"}},
            },
            "text": {"typography": {"text_color": "text-primary"}},
            "button": {"button_appearance": {"normal": {"color": "btn-primary"}}},
            "media": {"padding": {"all_padding": "2"}},
        },
    ),
    (
        MainDesignBlock(),
        {
            "layout": "grid",
            "spacing": {"all": "gap-4"},
            "background": [],
        },
    ),
    (
        MenuItemDesignBlock(),
        {
            "typography": {"font_weight": "font-bold"},
            "spacing": {"all": "gap-2"},
        },
    ),
]


def _bind(block: blocks.Block, value: dict) -> dict:
    """Bind lazy nested streams the same way the admin form state does."""
    block.get_form_state(value)
    return value


def _round_trip(block: blocks.Block, value: dict) -> tuple[dict, dict, dict]:
    full = _bind(block, block.to_python(value))
    sparse = block.get_prep_value(full)
    hydrated = _bind(block, block.to_python(sparse))
    return full, sparse, hydrated


def test_empty_design_omits_default_leaves_but_keeps_containers():
    block = InlineTextBlock()
    _, sparse, hydrated = _round_trip(block, {"text": "Hello"})
    design = sparse["design"]

    assert sparse["text"] == "Hello"
    assert "text_color" not in design["typography"]
    assert "all_padding" not in design["padding"]
    assert "border_width" not in design["border"]
    assert "width" not in design["size"]["width"]
    assert "background" not in design
    assert "responsive" not in sparse
    assert "show_when" not in sparse["visibility"]

    # Struct containers stay so nested defaults hydrate for the admin form.
    assert design["padding"] == {}
    assert design["typography"]["hover"] == {}
    assert design["size"]["height"] == {}
    assert sparse["visibility"]["condition"] == {}

    assert block.get_context(hydrated, {})["block_css"] == ""
    assert block.get_form_state(hydrated) == block.get_form_state(
        block.to_python({"text": "Hello"})
    )


def test_non_default_values_survive_and_still_render():
    block = InlineTextBlock()
    full, sparse, hydrated = _round_trip(
        block,
        {
            "text": "Hello",
            "design": {
                "typography": {
                    "text_color": "text-primary",
                    "font_size": "text-lg",
                },
                "padding": {"all_padding": "4"},
            },
            "responsive": [{"breakpoint": "md", "value": "p-8"}],
            "audience": {"audience": ["members"]},
            "visibility": {"switch_key": "demo", "show_when": False},
        },
    )

    assert sparse["design"]["typography"]["text_color"] == "text-primary"
    assert sparse["design"]["padding"]["all_padding"] == "4"
    assert sparse["visibility"]["show_when"] is False
    assert sparse["audience"]["audience"] == ["members"]
    assert sparse["responsive"][0]["value"]["value"] == "p-8"
    assert "breakpoint" not in sparse["responsive"][0]["value"]

    assert (
        block.get_context(full, {})["block_css"]
        == block.get_context(hydrated, {})["block_css"]
    )
    assert (
        block.get_context(full, {})["block_style"]
        == block.get_context(hydrated, {})["block_style"]
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "block,value",
    HANDLER_CASES,
    ids=[type(block).__name__ for block, _value in HANDLER_CASES],
)
def test_sparse_storage_preserves_handler_output(block, value):
    # get_searchable_content resolves ChoiceBlock choices, and
    # FontFamilyChoiceBlock looks up the default theme.
    full, sparse, hydrated = _round_trip(block, value)

    full_context = block.get_context(full, {})
    hydrated_context = block.get_context(hydrated, {})
    for key in CONTEXT_KEYS:
        if key in full_context or key in hydrated_context:
            assert full_context.get(key) == hydrated_context.get(key)

    assert block.get_form_state(full) == block.get_form_state(hydrated)
    assert block.get_api_representation(full) == block.get_api_representation(hydrated)
    assert block.get_searchable_content(full) == block.get_searchable_content(hydrated)
    assert sparse == block.get_prep_value(hydrated)


@pytest.mark.parametrize(
    "block,value",
    DESIGN_CASES,
    ids=[type(block).__name__ for block, _value in DESIGN_CASES],
)
def test_sparse_design_builders_are_unchanged(block, value):
    full, _sparse, hydrated = _round_trip(block, value)

    assert build_design_css(full) == build_design_css(hydrated)
    assert build_background_style(full) == build_background_style(hydrated)
    assert build_design_style(full) == build_design_style(hydrated)
    if hasattr(block, "get_default_css"):
        assert block.get_default_css(full) == block.get_default_css(hydrated)
        assert block.get_default_style(full) == block.get_default_style(hydrated)


def test_default_list_item_ids_are_stable():
    block = ImageBlock()
    full, sparse, hydrated = _round_trip(
        block,
        {
            "design": {
                "background": [
                    {
                        "type": "layer",
                        "value": {"layer_type": "solid", "color": "bg-base-200"},
                    }
                ]
            }
        },
    )

    layer = full["design"]["background"][0].value
    hydrated_stop_id = layer["gradient_stops"].bound_blocks[0].id
    sparse_stop_id = sparse["design"]["background"][0]["value"]["gradient_stops"][0][
        "id"
    ]
    assert sparse_stop_id == hydrated_stop_id
    assert block.get_form_state(full) == block.get_form_state(hydrated)


def test_field_layout_contexts_are_unchanged():
    for block, value, builder in [
        (
            FieldGroupLayoutBlock(),
            {
                "layout": {"layout": "row", "gap": "gap-4"},
                "size": {"width": {"width": "full"}},
            },
            build_field_layout_context,
        ),
        (
            FieldOptionLayoutBlock(),
            {
                "input": {"placement": "end", "visibility": "hidden"},
                "label": {"max_lines": 2},
            },
            build_field_option_context,
        ),
    ]:
        full, _sparse, hydrated = _round_trip(block, value)
        assert builder(full) == builder(hydrated)


def _walk_blocks(
    block: blocks.Block,
    path: str,
    seen: set[int] | None = None,
) -> Iterator[tuple[str, blocks.Block]]:
    """Yield ``(path, block)`` for a block and every nested child block."""
    seen = set() if seen is None else seen
    if id(block) in seen:
        return
    seen.add(id(block))
    yield path, block
    if isinstance(block, (blocks.StructBlock, blocks.StreamBlock)):
        for name, child in block.child_blocks.items():
            yield from _walk_blocks(child, f"{path}.{name}", seen)
    elif isinstance(block, blocks.ListBlock):
        yield from _walk_blocks(block.child_block, f"{path}[]", seen)


def test_every_model_stream_block_can_prepare_its_default():
    checked = 0
    for model in apps.get_models():
        for field in model._meta.get_fields():
            if not isinstance(field, StreamField):
                continue
            prefix = f"{model._meta.label}.{field.name}"
            for path, block in _walk_blocks(field.stream_block, prefix):
                checked += 1
                try:
                    block.get_prep_value(block.get_default())
                except Exception as exc:
                    raise AssertionError(
                        f"{path} cannot prepare its default: {exc}"
                    ) from exc
    assert checked
