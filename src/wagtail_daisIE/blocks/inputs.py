"""DaisyUI data-input component blocks.

Editors use these to design the look of inputs, including error and helper
states. They render the same markup the form builder produces, so a designed
form and a form page stay visually consistent.
"""

from __future__ import annotations

import logging
import re

from django.core.exceptions import FieldDoesNotExist
from django.core.validators import validate_slug
from django.utils.translation import gettext_lazy as _
from wagtail import blocks

from ..base_blocks import (
    FALLBACK_CHOICES,
    RENDER_CHOICES,
    UPLOAD_DISPLAY_CHOICES,
    ColorChoiceBlock,
    FieldGroupLayoutBlock,
    FieldGroupLayoutMixin,
    FieldLayoutBlock,
    FieldLayoutMixin,
    FieldOptionLayoutBlock,
    FieldOptionLayoutMixin,
    InlineMarkupBlock,
    ItemDesignBlock,
    LayoutBlock,
    ThemedBlock,
    TrayDesignBlock,
    TypographyDesignBlock,
)
from ..base_blocks.compact import DaisieStreamBlock
from ..base_blocks.css import build_background_style, build_class, build_design_css
from ..base_blocks.form_layout import collapsed_group
from ..choicelist import ChoiceList
from ..choices import (
    AUTOCOMPLETE_ARRANGEMENT_CHOICES,
    DAISYUI_BG_COLOR_CHOICES,
    MASK_SHAPE_CHOICES,
    OPTIONS_POSITION_CHOICES,
)
from ..choices.inputs import (
    CHOICE_COLOR_CHOICES,
    CHOICE_SIZE_CHOICES,
    FILE_COLOR_CHOICES,
    FILE_SIZE_CHOICES,
    INPUT_COLOR_CHOICES,
    INPUT_SIZE_CHOICES,
    INPUT_TYPE_CHOICES,
    RADIO_COLOR_CHOICES,
    RADIO_SIZE_CHOICES,
    RANGE_COLOR_CHOICES,
    RANGE_SIZE_CHOICES,
    RATING_SIZE_CHOICES,
    SELECT_COLOR_CHOICES,
    SELECT_SIZE_CHOICES,
    TEXTAREA_COLOR_CHOICES,
    TEXTAREA_SIZE_CHOICES,
    TOGGLE_COLOR_CHOICES,
    TOGGLE_SIZE_CHOICES,
)
from ..widgets import DaisyUISwatchWidget


logger = logging.getLogger(__name__)


def _split_options(value):
    if not value:
        return []
    text = str(value)
    if "\n" in text:
        return [line.strip() for line in text.splitlines() if line.strip()]
    return [item.strip() for item in text.split(",") if item.strip()]


_RANGE_RE = re.compile(
    r"^\s*(\d+)\s*(?:-|\.\.)\s*(\d+)(?:\s*(?:/|step)\s*(\d+))?\s*$",
    re.IGNORECASE,
)


def _expand_option_ranges(value):
    """Split option text and expand ranges like ``5-120`` or ``5-120/5``."""
    options = []
    for token in _split_options(value):
        match = _RANGE_RE.match(token)
        if not match:
            options.append(token)
            continue
        start, end, step = match.groups()
        start, end = int(start), int(end)
        step = int(step) if step else 1
        if step <= 0 or end < start:
            options.append(token)
            continue
        options.extend(str(number) for number in range(start, end + 1, step))
    return options


def _model_autocomplete_field(model: object, raw: str, default: str) -> str:
    """Resolve a configured field name, falling back to ``default``."""
    name = (raw or "").strip() or default
    if name in ("pk", "__str__"):
        return name
    try:
        model._meta.get_field(name)
    except FieldDoesNotExist:
        logger.warning(
            "Autocomplete block references unknown field %r on %s; using %r.",
            name,
            model._meta.label,
            default,
        )
        return default
    return name


def _model_autocomplete_options(
    key: str, request, page, value_field: str, label_field: str
) -> list[dict]:
    """Return bounded, deterministically ordered options for a context model.

    The configured queryset (including its eager loading) is used, ordered by
    ``pk`` unless it already defines an order, and capped at the feed's default
    ``choice_limit`` so large tables never render unbounded option lists.
    """
    from ..dynamic.feeds import DEFAULT_CHOICE_LIMIT
    from ..dynamic.querysets import base_queryset
    from ..dynamic.registry import get_context_model

    config = get_context_model(key)
    if config is None or config.model is None:
        return []
    queryset = base_queryset(config, request, page)
    if queryset is None:
        return []

    model = config.model
    value_field = _model_autocomplete_field(model, value_field, "pk")
    label_field = _model_autocomplete_field(model, label_field, "__str__")
    if not queryset.ordered:
        queryset = queryset.order_by("pk")

    options = []
    for obj in queryset[:DEFAULT_CHOICE_LIMIT]:
        value = obj.pk if value_field == "pk" else getattr(obj, value_field, "")
        label = str(obj) if label_field == "__str__" else getattr(obj, label_field, "")
        options.append({"value": value, "label": label})
    return options


HELPER_POSITION_CHOICES = ChoiceList(
    [
        ("below", _("Below label")),
        ("above", _("Above label")),
        ("inline", _("Inline with label")),
    ],
    "HELPER_POSITION_CHOICES",
)


class HelperTextMixin:
    """Resolve helper placement and design for a checkbox-like field."""

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        value = value or {}
        design = value.get("helper_design") or {}
        position = value.get("helper_position") or "below"
        context["helper_position"] = position
        context["helper_above"] = position == "above"
        context["helper_below"] = position == "below"
        context["helper_inline"] = position == "inline"
        context["helper_css"] = build_design_css(design)
        context["helper_style"] = build_background_style(design)
        return context


class InputBlock(FieldLayoutMixin, ThemedBlock):
    label = InlineMarkupBlock(max_length=255)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Field name")
    )
    input_type = blocks.ChoiceBlock(choices=INPUT_TYPE_CHOICES, default="text")
    placeholder = blocks.CharBlock(max_length=255, required=False, blank=True)
    value = blocks.CharBlock(
        max_length=255, required=False, blank=True, label=_("Default value")
    )
    color = blocks.ChoiceBlock(
        choices=INPUT_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=INPUT_SIZE_CHOICES, required=False)
    required = blocks.BooleanBlock(default=False, required=False)
    helper_text = InlineMarkupBlock(max_length=255, required=False, blank=True)
    error_text = InlineMarkupBlock(
        max_length=255,
        required=False,
        blank=True,
        label=_("Error message"),
        help_text=_("Shows the error state."),
    )
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )

    class Meta:
        icon = "edit"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/input.html"
        form_layout = blocks.BlockGroup(
            children=[
                "input_type",
                "required",
                "label",
                "name",
                blocks.BlockGroup(
                    heading=_("Field helpers"),
                    children=[
                        "placeholder",
                        "value",
                        "helper_text",
                        "error_text",
                    ],
                    classname="collapsed",
                ),
                blocks.BlockGroup(
                    heading=_("Design presets"),
                    children=[
                        "color",
                        "size",
                    ],
                    classname="collapsed",
                ),
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=["design", "audience"],
        )


class TextareaBlock(FieldLayoutMixin, ThemedBlock):
    label = InlineMarkupBlock(max_length=255)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Field name")
    )
    placeholder = blocks.CharBlock(max_length=255, required=False, blank=True)
    rows = blocks.IntegerBlock(min_value=2, max_value=20, default=3)
    color = blocks.ChoiceBlock(
        choices=TEXTAREA_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=TEXTAREA_SIZE_CHOICES, required=False)
    required = blocks.BooleanBlock(default=False, required=False)
    helper_text = InlineMarkupBlock(max_length=255, required=False, blank=True)
    error_text = InlineMarkupBlock(
        max_length=255, required=False, blank=True, label=_("Error message")
    )
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )

    class Meta:
        icon = "edit"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/textarea.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "placeholder",
                "rows",
                "required",
                "helper_text",
                "error_text",
                "color",
                "size",
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=["design", "audience"],
        )


class SelectBlock(FieldLayoutMixin, ThemedBlock):
    label = InlineMarkupBlock(max_length=255)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Field name")
    )
    options = blocks.TextBlock(
        help_text=_("One option per line, or comma separated."),
    )
    placeholder = blocks.CharBlock(max_length=255, required=False, blank=True)
    color = blocks.ChoiceBlock(
        choices=SELECT_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=SELECT_SIZE_CHOICES, required=False)
    helper_text = InlineMarkupBlock(max_length=255, required=False, blank=True)
    error_text = InlineMarkupBlock(
        max_length=255, required=False, blank=True, label=_("Error message")
    )
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        context["select_options"] = _split_options((value or {}).get("options"))
        return context

    class Meta:
        icon = "list-ul"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/select.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "options",
                "placeholder",
                "helper_text",
                "error_text",
                "color",
                "size",
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=["design", "audience"],
        )


class CheckboxBlock(FieldLayoutMixin, HelperTextMixin, ThemedBlock):
    label = InlineMarkupBlock(max_length=255)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Field name")
    )
    checked = blocks.BooleanBlock(
        default=False, required=False, label=_("Checked by default")
    )
    color = blocks.ChoiceBlock(
        choices=CHOICE_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=CHOICE_SIZE_CHOICES, required=False)
    helper_text = InlineMarkupBlock(max_length=255, required=False, blank=True)
    helper_position = blocks.ChoiceBlock(
        choices=HELPER_POSITION_CHOICES,
        default="below",
        required=False,
        label=_("Helper position"),
    )
    helper_design = TypographyDesignBlock(
        required=False,
        label=_("Helper design"),
    )
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )

    class Meta:
        icon = "tick-inverse"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/checkbox.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "checked",
                "helper_text",
                "helper_position",
                "color",
                "size",
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=["helper_design", "design", "audience"],
        )


class ToggleBlock(FieldLayoutMixin, HelperTextMixin, ThemedBlock):
    label = InlineMarkupBlock(
        max_length=255,
        help_text=_(
            "The visible label. Also used as the form field label when this "
            "toggle is used as an input."
        ),
    )
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Field name")
    )
    logic_label = blocks.CharBlock(
        max_length=255,
        required=False,
        blank=True,
        label=_("Logic label"),
        help_text=_("A friendly name shown when choosing this key elsewhere."),
    )
    logic_key = blocks.CharBlock(
        max_length=64,
        required=False,
        blank=True,
        validators=[validate_slug],
        label=_("Logic key"),
        help_text=_(
            "Unique key used by blocks that this switch controls. Leave empty "
            "to use the toggle only as a form field."
        ),
    )
    checked = blocks.BooleanBlock(
        default=False,
        required=False,
        label=_("On by default"),
        help_text=_("The switch starts on when the page loads."),
    )
    color = blocks.ChoiceBlock(
        choices=TOGGLE_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=TOGGLE_SIZE_CHOICES, required=False)
    helper_text = InlineMarkupBlock(max_length=255, required=False, blank=True)
    helper_position = blocks.ChoiceBlock(
        choices=HELPER_POSITION_CHOICES,
        default="below",
        required=False,
        label=_("Helper position"),
    )
    helper_design = TypographyDesignBlock(
        required=False,
        label=_("Helper design"),
    )
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )

    class Meta:
        icon = "cog"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/toggle.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "helper_text",
                "helper_position",
                "color",
                "size",
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=[
                "logic_label",
                "logic_key",
                "checked",
                "helper_design",
                "design",
                "audience",
            ],
        )


class RadioBlock(FieldGroupLayoutMixin, FieldOptionLayoutMixin, ThemedBlock):
    label = InlineMarkupBlock(max_length=255)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Group name")
    )
    options = blocks.TextBlock(
        help_text=_("One option per line, or comma separated."),
    )
    color = blocks.ChoiceBlock(
        choices=RADIO_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=RADIO_SIZE_CHOICES, required=False)
    group_layout = FieldGroupLayoutBlock(
        required=False,
        label=_("Choice layout"),
    )
    option_layout = FieldOptionLayoutBlock(
        required=False,
        label=_("Option layout"),
    )

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        context["radio_options"] = _split_options((value or {}).get("options"))
        return context

    class Meta:
        icon = "radio-empty"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/radio.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "options",
                "color",
                "size",
                collapsed_group(
                    _("Choice layout"), "group_layout", "option_layout", icon="sliders"
                ),
            ],
            settings=["design", "audience"],
        )


class RangeBlock(FieldLayoutMixin, ThemedBlock):
    label = InlineMarkupBlock(max_length=255)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Field name")
    )
    minimum = blocks.IntegerBlock(default=0)
    maximum = blocks.IntegerBlock(default=100)
    step = blocks.IntegerBlock(min_value=1, default=1)
    value = blocks.IntegerBlock(default=40)
    color = blocks.ChoiceBlock(
        choices=RANGE_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=RANGE_SIZE_CHOICES, required=False)
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )

    class Meta:
        icon = "minus"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/range.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "minimum",
                "maximum",
                "step",
                "value",
                "color",
                "size",
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=["design", "audience"],
        )


class RatingBlock(FieldLayoutMixin, ThemedBlock):
    label = InlineMarkupBlock(max_length=255, required=False)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Group name")
    )
    maximum = blocks.IntegerBlock(
        min_value=1,
        max_value=10,
        default=5,
        label=_("Number of items"),
        help_text=_("How many selectable items, e.g. 5 for a five-star rating."),
    )
    value = blocks.IntegerBlock(default=0, label=_("Selected"))
    size = blocks.ChoiceBlock(choices=RATING_SIZE_CHOICES, required=False)
    shape = blocks.ChoiceBlock(
        choices=MASK_SHAPE_CHOICES,
        default="mask-star",
        help_text=_("Mask applied to each item."),
    )
    color = ColorChoiceBlock(
        choices=DAISYUI_BG_COLOR_CHOICES,
        required=False,
        widget=DaisyUISwatchWidget(prefix="bg"),
    )
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )
    star_colors = blocks.ListBlock(
        ColorChoiceBlock(
            choices=DAISYUI_BG_COLOR_CHOICES,
            required=False,
            widget=DaisyUISwatchWidget(prefix="bg"),
        ),
        required=False,
        label=_("Individual colors"),
        help_text=_(
            "Optional. One color per item, in order; overrides the color above."
        ),
    )

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        value = value or {}
        maximum = int(value.get("maximum", 5) or 5)
        selected = int(value.get("value", 0) or 0)
        base_color = value.get("color") or ""
        star_colors = list(value.get("star_colors") or [])
        stars = []
        for index in range(1, maximum + 1):
            override = star_colors[index - 1] if index - 1 < len(star_colors) else ""
            stars.append(
                {
                    "value": index,
                    "checked": index == selected,
                    "color": override or base_color,
                }
            )
        context["stars"] = stars
        context["shape"] = value.get("shape") or "mask-star"
        return context

    class Meta:
        icon = "pick"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/rating.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "maximum",
                "value",
                "size",
                "shape",
                "color",
                "star_colors",
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=["design", "audience"],
        )


class FileInputBlock(FieldLayoutMixin, ThemedBlock):
    label = InlineMarkupBlock(max_length=255)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Field name")
    )
    display = blocks.ChoiceBlock(
        choices=UPLOAD_DISPLAY_CHOICES,
        default="default",
        required=False,
        label=_("Presentation"),
    )
    multiple = blocks.BooleanBlock(
        default=False,
        required=False,
        label=_("Allow multiple files"),
        help_text=_("Shown as an attachment tray."),
    )
    render = blocks.ChoiceBlock(
        choices=RENDER_CHOICES,
        default="thumbnail",
        required=False,
        label=_("Item rendering"),
    )
    fallback = blocks.ChoiceBlock(
        choices=FALLBACK_CHOICES,
        default="icon",
        required=False,
        label=_("Empty fallback"),
    )
    accept = blocks.CharBlock(
        max_length=255, required=False, blank=True, label=_("Accepted types")
    )
    color = blocks.ChoiceBlock(
        choices=FILE_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=FILE_SIZE_CHOICES, required=False)
    helper_text = InlineMarkupBlock(max_length=255, required=False, blank=True)
    tray_design = TrayDesignBlock()
    item_design = ItemDesignBlock()
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        value = value or {}
        display = value.get("display") or "default"
        context["file_display"] = display
        context["file_multiple"] = display == "attachments" or bool(
            value.get("multiple")
        )
        context["file_render"] = value.get("render") or "thumbnail"
        context["file_fallback"] = value.get("fallback") or "icon"
        context["file_tray_css"] = build_design_css(value.get("tray_design"))
        context["file_item_css"] = build_design_css(value.get("item_design"))
        return context

    class Meta:
        icon = "upload"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/file.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "display",
                "multiple",
                "render",
                "fallback",
                "accept",
                "helper_text",
                "color",
                "size",
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=["design", "tray_design", "item_design", "audience"],
        )


def _context_model_choices():
    from ..dynamic.registry import get_context_model_choices

    return get_context_model_choices()


class AutocompleteSelectMultipleBlock(FieldLayoutMixin, ThemedBlock):
    """A searchable multi-select, with static or model-backed options."""

    label = InlineMarkupBlock(max_length=255)
    name = blocks.CharBlock(
        max_length=64, required=False, blank=True, label=_("Field name")
    )
    options_source = blocks.ChoiceBlock(
        choices=_context_model_choices,
        required=False,
        blank=True,
        label=_("Options from"),
        help_text=_("Use a configured context model instead of the options below."),
    )
    options = blocks.TextBlock(
        required=False,
        blank=True,
        help_text=_(
            "One option per line or comma separated. Ranges like 5-120/5 work."
        ),
    )
    selected = blocks.TextBlock(
        required=False,
        blank=True,
        label=_("Selected by default"),
        help_text=_("One or more option values, comma separated."),
    )
    value_field = blocks.CharBlock(
        default="pk", required=False, blank=True, label=_("Value field")
    )
    label_field = blocks.CharBlock(
        default="__str__", required=False, blank=True, label=_("Label field")
    )
    placeholder = blocks.CharBlock(max_length=255, required=False, blank=True)
    color = blocks.ChoiceBlock(
        choices=INPUT_COLOR_CHOICES, required=False, label=_("Colour")
    )
    size = blocks.ChoiceBlock(choices=INPUT_SIZE_CHOICES, required=False)
    required = blocks.BooleanBlock(default=False, required=False)
    helper_text = InlineMarkupBlock(max_length=255, required=False, blank=True)
    error_text = InlineMarkupBlock(max_length=255, required=False, blank=True)
    arrangement = blocks.ChoiceBlock(
        choices=AUTOCOMPLETE_ARRANGEMENT_CHOICES,
        default="tokens_input",
        required=False,
        label=_("Arrangement"),
        help_text=_("Which part comes first when the field is not inline."),
    )
    options_position = blocks.ChoiceBlock(
        choices=OPTIONS_POSITION_CHOICES,
        default="below",
        required=False,
        label=_("Options position"),
    )
    layout_design = LayoutBlock()
    tray_design = TrayDesignBlock()
    item_design = ItemDesignBlock()
    field_layout = FieldLayoutBlock(
        required=False,
        label=_("Field layout"),
    )

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        value = value or {}
        context["autocomplete_input_css"] = build_class(
            "input input-bordered w-full",
            value.get("color"),
            value.get("size"),
            "input-error" if value.get("error_text") else "",
        )
        context["autocomplete_layout_css"] = build_design_css(
            value.get("layout_design")
        )
        context["autocomplete_arrangement"] = value.get("arrangement") or "tokens_input"
        context["autocomplete_options_position"] = (
            value.get("options_position") or "below"
        )
        context["autocomplete_tray_css"] = build_design_css(value.get("tray_design"))
        context["autocomplete_item_css"] = build_design_css(value.get("item_design"))
        source = (value.get("options_source") or "").strip()
        request = (parent_context or {}).get("request")
        page = (parent_context or {}).get("page") or (parent_context or {}).get("self")
        if source:
            options = _model_autocomplete_options(
                source,
                request,
                page,
                value.get("value_field"),
                value.get("label_field"),
            )
        else:
            options = [
                {"value": option, "label": option}
                for option in _expand_option_ranges(value.get("options"))
            ]
        selected = set(_split_options(value.get("selected")))
        for option in options:
            option["selected"] = str(option["value"]) in selected
        context["autocomplete_options"] = options
        context["autocomplete_placeholder"] = value.get("placeholder") or ""
        return context

    class Meta:
        icon = "list-ul"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/autocomplete.html"
        form_layout = blocks.BlockGroup(
            children=[
                "label",
                "name",
                "options_source",
                "options",
                "selected",
                "value_field",
                "label_field",
                "placeholder",
                "color",
                "size",
                "required",
                "helper_text",
                "error_text",
                "arrangement",
                "options_position",
                collapsed_group(_("Field layout"), "field_layout", icon="sliders"),
            ],
            settings=[
                "design",
                "layout_design",
                "tray_design",
                "item_design",
                "audience",
            ],
        )


FIELD_BLOCKS = [
    ("input", InputBlock()),
    ("textarea", TextareaBlock()),
    ("select", SelectBlock()),
    ("checkbox", CheckboxBlock()),
    ("toggle", ToggleBlock()),
    ("radio", RadioBlock()),
    ("range", RangeBlock()),
    ("rating", RatingBlock()),
    ("file", FileInputBlock()),
]

#: The autocomplete block is deliberately *not* part of the top-level palette:
#: adding it there would change every model ``StreamField``'s frozen child list
#: and force migrations. It is offered through the keyed nested streams
#: (``FieldsetBlock``, ``ActionFormBlock`` and tabs) instead.
AUTOCOMPLETE_BLOCKS = [("autocomplete", AutocompleteSelectMultipleBlock())]


class FieldsetBlock(FieldGroupLayoutMixin, ThemedBlock):
    legend = InlineMarkupBlock(max_length=255)
    description = InlineMarkupBlock(max_length=255, required=False, blank=True)
    content = DaisieStreamBlock(
        [*FIELD_BLOCKS, *AUTOCOMPLETE_BLOCKS], label=_("Fields")
    )
    group_layout = FieldGroupLayoutBlock(
        required=False,
        label=_("Choice layout"),
    )

    class Meta:
        icon = "folder-open-inverse"
        group = _("Data input")
        collapsed = True
        template = "wagtail_daisIE/blocks/inputs/fieldset.html"
        form_layout = blocks.BlockGroup(
            children=[
                "legend",
                "description",
                "content",
                collapsed_group(_("Choice layout"), "group_layout", icon="bars"),
            ],
            settings=["design", "audience"],
        )


__all__ = [
    "AUTOCOMPLETE_BLOCKS",
    "AutocompleteSelectMultipleBlock",
    "FIELD_BLOCKS",
    "FileInputBlock",
    "FieldsetBlock",
    "INPUT_BLOCKS",
]


INPUT_BLOCKS = [*FIELD_BLOCKS, ("fieldset", FieldsetBlock())]
