"""Rendering matrix for every block that declares a ``field_layout``."""

from __future__ import annotations

import re

import pytest

from wagtail_daisIE.blocks.inputs import (
    AutocompleteSelectMultipleBlock,
    FieldsetBlock,
    FileInputBlock,
    InputBlock,
    RadioBlock,
    RangeBlock,
    RatingBlock,
    SelectBlock,
    TextareaBlock,
)


pytestmark = pytest.mark.django_db


FIELD_CASES = [
    (InputBlock, "input"),
    (TextareaBlock, "textarea"),
    (SelectBlock, "select"),
    (RangeBlock, "range"),
    (RatingBlock, "rating"),
    (FileInputBlock, "file"),
    (AutocompleteSelectMultipleBlock, "autocomplete"),
]
FIELD_IDS = [case[1] for case in FIELD_CASES]

# Blocks whose template has no ``help`` part.
NO_HELP_PARTS = {"range", "rating"}

#: Blocks that name the control with ``aria-labelledby`` instead of ``for=``.
GROUP_LABELLED_PARTS = {"rating"}

LABEL = "Field"
HELPER = "Helper text"


def _wrapper_classes(html: str, attribute: str, part: str) -> str:
    import re

    match = re.search(
        rf'<[a-z]+ class="([^"]*)"[^>]*data-daisie-{attribute}="{part}"', html
    )
    assert match is not None, f"missing {attribute} {part} part"
    return match.group(1)


def _part(html: str, part: str) -> str:
    return _wrapper_classes(html, "field-part", part)


def _value(block_class, field_layout=None):
    value = {
        "label": LABEL,
        "name": "field",
        "helper_text": HELPER,
        "design": {},
        "audience": {},
    }
    if block_class is SelectBlock:
        value["options"] = "One\nTwo"
    if block_class is AutocompleteSelectMultipleBlock:
        value["options"] = "One\nTwo"
    if field_layout is not None:
        value["field_layout"] = field_layout
    return value


def _input_tag(html):
    """Return the first form control tag, which carries the accessibility name."""
    match = re.search(r"<(?:input|select|textarea|button)\b[^>]*>", html)
    assert match is not None, "no form control rendered"
    return match.group(0)


def _group_tag(html):
    """Return the element that names a group control (e.g. a radio group)."""
    match = re.search(r'<[^>]*role="group"[^>]*>', html)
    assert match is not None, "no group control rendered"
    return match.group(0)


def _labelled_control(html, name):
    """Return the control that carries the field's accessibility name."""
    if name in GROUP_LABELLED_PARTS:
        return _group_tag(html)
    return _input_tag(html)


def _render(block_class, field_layout=None):
    return block_class().render(_value(block_class, field_layout), context={"id": "f"})


@pytest.mark.parametrize(("block_class", "_name"), FIELD_CASES, ids=FIELD_IDS)
class TestFieldLayoutMatrix:
    def test_row_defaults(self, block_class, _name):
        html = _render(block_class, {"layout": {"layout": "row"}})
        assert "flex flex-row grow" in html
        assert _part(html, "input") == "order-first"
        assert _part(html, "label") == "order-none"
        if _name not in NO_HELP_PARTS:
            assert _part(html, "help") == "order-last"

    def test_column_defaults(self, block_class, _name):
        html = _render(block_class, {"layout": {"layout": "column"}})
        assert "flex flex-col grow" in html
        assert _part(html, "label") == "order-first"
        assert _part(html, "input") == "order-none"
        if _name not in NO_HELP_PARTS:
            assert _part(html, "help") == "order-last"

    def test_explicit_placement(self, block_class, _name):
        html = _render(
            block_class,
            {
                "layout": {"layout": "row"},
                "input": {"placement": "end"},
                "label": {"placement": "start"},
                "help": {"placement": "middle"},
            },
        )
        assert _part(html, "input") == "order-last"
        assert _part(html, "label") == "order-first"
        if _name not in NO_HELP_PARTS:
            assert _part(html, "help") == "order-none"

    def test_grid_spans(self, block_class, _name):
        html = _render(
            block_class,
            {
                "layout": {"layout": "grid", "columns": 2},
                "input": {
                    "placement": "grid",
                    "item": {
                        "grid_column_start": "col-start-2",
                        "grid_column_span": "col-span-2",
                        "grid_row_start": "row-start-1",
                        "grid_row_span": "row-span-2",
                        "justify_self": "justify-self-end",
                    },
                },
                "label": {
                    "item": {"grid_row_span": "row-span-2", "align_self": "self-center"}
                },
            },
        )
        assert "grid grow grid-cols-1 sm:grid-cols-2" in html
        input_classes = set(_part(html, "input").split())
        assert {
            "col-start-2",
            "col-span-2",
            "row-start-1",
            "row-span-2",
            "justify-self-end",
        } <= input_classes
        assert {"row-span-2", "self-center"} <= set(_part(html, "label").split())
        assert not any(name.startswith("order-") for name in input_classes)

    def test_hidden_input_still_renders(self, block_class, _name):
        html = _render(
            block_class,
            {"layout": {"layout": "row"}, "input": {"visibility": "hidden"}},
        )
        assert "hidden" in _part(html, "input").split()
        assert _part(html, "input") != ""

    def test_sr_only_input_keeps_label_and_help(self, block_class, _name):
        html = _render(
            block_class,
            {"layout": {"layout": "row"}, "input": {"visibility": "sr-only"}},
        )
        assert "sr-only" in _part(html, "input").split()
        assert _part(html, "label") == "order-none"
        if _name in GROUP_LABELLED_PARTS:
            assert 'aria-labelledby="daisie-f-label"' in html
            assert 'aria-label="' not in _group_tag(html)
        else:
            assert 'for="daisie-f"' in html
            assert 'aria-label="' not in _input_tag(html)

    def test_hidden_label_uses_aria_per_block(self, block_class, _name):
        html = _render(
            block_class,
            {"layout": {"layout": "row"}, "label": {"visibility": "hidden"}},
        )
        assert 'data-daisie-field-part="label"' not in html
        assert f'aria-label="{LABEL}"' in _labelled_control(html, _name)

    def test_sr_only_label_keeps_association(self, block_class, _name):
        html = _render(
            block_class,
            {"layout": {"layout": "row"}, "label": {"visibility": "sr-only"}},
        )
        assert "sr-only" in _part(html, "label").split()
        if _name in GROUP_LABELLED_PARTS:
            assert 'aria-labelledby="daisie-f-label"' in html
        else:
            assert 'for="daisie-f"' in html

    def test_hidden_help_omits_helper(self, block_class, _name):
        html = _render(
            block_class,
            {"layout": {"layout": "row"}, "help": {"visibility": "hidden"}},
        )
        assert 'data-daisie-field-part="help"' not in html
        assert "aria-describedby" not in html


class TestFieldsetAndRadioLayout:
    def test_fieldset_group_layout(self):
        block = FieldsetBlock()
        value = {
            "legend": "Group",
            "content": [
                {
                    "type": "input",
                    "value": {"label": "Nested", "design": {}, "audience": {}},
                }
            ],
            "design": {},
            "audience": {},
        }
        for layout, expected in (
            ({"layout": "row"}, "flex flex-row grow"),
            ({"layout": "column"}, "flex flex-col grow"),
            ({"layout": "grid", "columns": 2}, "grid grow grid-cols-1 sm:grid-cols-2"),
        ):
            value["group_layout"] = {"layout": layout}
            html = block.render(value, context={"id": "g"})
            assert "data-daisie-field-group" in html
            assert expected in html

    def test_radio_group_and_option_layout(self):
        value = {
            "label": "Choose",
            "name": "choice",
            "options": "A,B",
            "group_layout": {"layout": {"layout": "grid", "columns": 2}},
            "option_layout": {
                "input": {"placement": "end"},
                "label": {"placement": "start"},
            },
            "design": {},
            "audience": {},
        }
        html = RadioBlock().render(value, context={"id": "r"})
        assert "data-daisie-option-group" in html
        assert "grid grow grid-cols-1 sm:grid-cols-2" in html
        assert "order-last" in html
        assert "order-first" in html

    def test_radio_hidden_option_label_sets_aria(self):
        value = {
            "label": "Choose",
            "name": "choice",
            "options": "A,B",
            "option_layout": {"label": {"visibility": "hidden"}},
            "design": {},
            "audience": {},
        }
        html = RadioBlock().render(value, context={"id": "r"})
        assert 'data-daisie-option-part="label"' not in html
        assert 'aria-label="A"' in html
