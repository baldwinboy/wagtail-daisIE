"""Pure CSS class builders for the design blocks.

Each builder takes the raw ``value`` dict of a design child block and returns
the space-separated list of utility classes it maps to. The builders are used
both by the individual design blocks (in their :meth:`get_context`) and by
:func:`build_design_css` to aggregate the whole :class:`DesignBlock` value into
the ``block_css`` template variable.
"""

import re

from wagtail_daisIE.choices import GRID_COLUMNS, MAIN_LAYOUT_CLASSES
from wagtail_daisIE.choices.utils import normalize_auto_class

from .responsive import build_responsive_css
from .utils import build_border_width, build_class


def merge_block_css(parent_context, own):
    """Combine inherited ``block_css`` from ``parent_context`` with ``own``.

    Blocks are reused inside both pages and menus. A menu may inject default
    ``block_css`` through the parent context (see ``MenuItemDesignBlock``), so
    each design block prepends whatever it inherited before appending its own
    classes. Per-block settings therefore come last and win where CSS order
    allows.
    """
    inherited = (parent_context or {}).get("block_css", "")
    return build_class(inherited, own)


_ASPECT_CLASSES = {
    "auto": "aspect-auto",
    "square": "aspect-square",
    "video": "aspect-video",
}


def build_aspect_css(value):
    """Map a media aspect-ratio value to its Tailwind utility class.

    Editors store the friendly value (``video``, ``square``, ``16:9``); the
    rendered class must be the corresponding ``aspect-*`` utility. Already
    prefixed values are returned unchanged for stored legacy content.
    """
    if not isinstance(value, str):
        return ""
    normalized = value.strip().lower()
    if not normalized:
        return ""
    if normalized in _ASPECT_CLASSES:
        return _ASPECT_CLASSES[normalized]
    if normalized.startswith("aspect-"):
        return normalized
    match = re.fullmatch(r"(\d+):(\d+)", normalized)
    if match:
        return f"aspect-[{match.group(1)}/{match.group(2)}]"
    return ""


def build_size_css(value):
    """CSS classes for a size block (``InlineSizeBlock``/``BlockSizeBlock``).

    Width and height are nested struct values, so both the plain field values
    and the nested sub-fields are handled.
    """
    if not value:
        return ""
    size = normalize_auto_class(value.get("size", ""), "size-")
    width = value.get("width", "")
    height = value.get("height", "")
    if isinstance(width, dict):
        width = build_class(
            normalize_auto_class(width.get("width", ""), "w-"),
            normalize_auto_class(width.get("min_width", ""), "min-w-"),
            normalize_auto_class(
                width.get("max_width", ""), "max-w-", allow_auto=False
            ),
        )
    else:
        width = normalize_auto_class(width, "w-")
    if isinstance(height, dict):
        height = build_class(
            normalize_auto_class(height.get("height", ""), "h-"),
            normalize_auto_class(height.get("min_height", ""), "min-h-"),
            normalize_auto_class(
                height.get("max_height", ""), "max-h-", allow_auto=False
            ),
        )
    else:
        height = normalize_auto_class(height, "h-")
    return build_class(
        size,
        width,
        height,
        build_aspect_css(value.get("aspect", "")),
        build_passthrough_css(value.get("scroll", "")),
    )


def build_media_size_css(value):
    """Return the media size classes, including the aspect ratio."""
    return build_size_css(value)


def build_spacing_css(value):
    if not value:
        return ""
    return build_class(
        value.get("all", ""),
        value.get("horizontal", ""),
        value.get("vertical", ""),
    )


def build_background_css(value):
    if not value:
        return ""
    return build_class(
        value.get("bg_color", ""),
        value.get("bg_image", ""),
    )


def build_background_style(value) -> str:
    """Return a literal ``background`` declaration for a design value."""
    background = (value or {}).get("background")
    if not background or isinstance(background, dict):
        return ""
    from .background_layer import BackgroundStreamBlock

    css = BackgroundStreamBlock().get_css(background)
    return f"background: {css}" if css else ""


def build_border_css(value):
    if not value:
        return ""
    border_width = value.get("border_width")
    if not border_width or border_width <= 0:
        return ""
    border_style = value.get("border_style", "")
    if border_style and not border_style.startswith("border-"):
        border_style = f"border-{border_style}"
    return build_class(
        build_border_width(border_width),
        value.get("border_color", ""),
        border_style,
    )


def build_padding_css(value):
    if not value:
        return ""
    return build_class(
        value.get("all_padding", ""),
        value.get("top", ""),
        value.get("right", ""),
        value.get("bottom", ""),
        value.get("left", ""),
    )


def build_margin_css(value):
    if not value:
        return ""
    return build_class(
        normalize_auto_class(value.get("all_margins", ""), "m-"),
        normalize_auto_class(value.get("top", ""), "mt-"),
        normalize_auto_class(value.get("right", ""), "mr-"),
        normalize_auto_class(value.get("bottom", ""), "mb-"),
        normalize_auto_class(value.get("left", ""), "ml-"),
    )


def build_box_css(value):
    if not value:
        return ""
    return build_class(
        value.get("rounded", ""),
        value.get("shadow", ""),
    )


def build_typography_state_css(value, variant=""):
    """Colour/decoration classes for one interaction state (``hover``/``active``)."""
    if not value:
        return ""
    prefix = f"{variant}:" if variant else ""
    return build_class(
        *(
            f"{prefix}{token}"
            for token in (
                value.get("text_color", ""),
                value.get("text_decoration", ""),
                value.get("decoration_color", ""),
                value.get("decoration_thickness", ""),
            )
            if token
        )
    )


def build_placeholder_css(value):
    """Placeholder colour as a ``placeholder:`` utility (``::placeholder``)."""
    token = value.get("placeholder_color", "") if value else ""
    return f"placeholder:{token}" if token else ""


def build_typography_css(value):
    if not value:
        return ""
    font_family = value.get("font_family", "")
    if font_family and not font_family.startswith("font-"):
        font_family = f"font-{font_family}"
    return build_class(
        value.get("text_color", ""),
        build_placeholder_css(value),
        font_family,
        value.get("font_size", ""),
        value.get("font_weight", ""),
        value.get("text_align", ""),
        value.get("line_height", ""),
        value.get("letter_spacing", ""),
        value.get("text_decoration", ""),
        value.get("decoration_color", ""),
        value.get("decoration_thickness", ""),
        build_typography_state_css(value.get("hover"), "hover"),
        build_typography_state_css(value.get("active"), "active"),
    )


def build_line_clamp_css(value):
    """Return the line-clamp utility for a ``TypographyDesignBlock`` value."""
    return f"line-clamp-{value}" if value else ""


def build_button_state_css(value, variant=""):
    if not value:
        return ""
    prefix = f"{variant}:" if variant else ""
    color = value.get("color")
    style = value.get("style")
    size = value.get("size")
    behavior = value.get("behavior")
    modifier = value.get("modifier")

    return build_class(
        *(f"{prefix}{v}" for v in [color, style, size, behavior, modifier] if v)
    )


def build_button_css(value):
    if not value:
        return ""
    normal = value.get("normal")
    hover = value.get("hover")
    active = value.get("active")
    return build_class(
        "btn",
        build_button_state_css(normal),
        build_button_state_css(hover, variant="hover"),
        build_button_state_css(active, variant="active"),
    )


_BUTTON_STATE_KEYS = ("color", "style", "size", "behavior", "modifier")


def build_button_appearance_css(value, fallback="btn"):
    """Return button appearance classes, or ``fallback`` when unconfigured.

    An appearance whose states carry no utility contributes nothing, so the
    caller's fallback (for example ``"btn btn-sm"``) is preserved.
    """
    if not value:
        return fallback
    for state in ("normal", "hover", "active"):
        state_value = value.get(state) or {}
        if any(state_value.get(key) for key in _BUTTON_STATE_KEYS):
            return build_button_css(value) or fallback
    return fallback


def build_table_border_spacing_css(value):
    """CSS classes for the nested table border spacing block.

    ``all_spacing`` applies to both axes; ``horizontal``/``vertical`` override
    one axis each. Values are Tailwind spacing steps (``n * 0.25rem``), emitted
    as the numeric ``border-spacing-*`` utilities.
    """
    if not value:
        return ""
    return build_class(
        *(
            f"{prefix}-{value.get(key)}" if value.get(key) else ""
            for prefix, key in (
                ("border-spacing", "all_spacing"),
                ("border-spacing-x", "horizontal"),
                ("border-spacing-y", "vertical"),
            )
        )
    )


def build_table_css(value):
    if not value:
        return ""
    return build_class(
        "table",
        value.get("table_size"),
        value.get("table_border_style"),
        build_table_border_spacing_css(value.get("table_border_spacing")),
        "table-zebra" if value.get("table_zebra_rows") else "",
        "table-pin-rows" if value.get("table_pin_rows") else "",
        "table-pin-cols" if value.get("table_pin_columns") else "",
    )


def build_layout_css(value):
    if not value:
        return ""
    return MAIN_LAYOUT_CLASSES.get(value, "")


def build_grid_css(value):
    """Responsive grid-column classes for a stored column-count choice."""
    if not value:
        return ""
    try:
        columns = int(value)
    except (TypeError, ValueError):
        return ""
    return GRID_COLUMNS.get(columns, "")


def build_layout_item_css(value, *, grid: bool = False) -> str:
    """Classes for one direct child of a layout container.

    ``value`` is the ``LayoutItemBlock.design`` value. Empty fields contribute
    nothing. Grid-only utilities are omitted outside a grid.
    """
    if not value:
        return ""

    classes = [
        value.get("grow", ""),
        value.get("shrink", ""),
        value.get("basis", ""),
        value.get("width", ""),
        build_margin_css(value.get("margin")),
        value.get("order", ""),
        value.get("align_self", ""),
    ]
    if grid:
        classes.extend(
            [
                value.get("grid_column_start", ""),
                value.get("grid_column_span", ""),
                value.get("grid_row_start", ""),
                value.get("grid_row_span", ""),
                value.get("justify_self", ""),
            ]
        )
    return build_class(*classes)


def build_passthrough_css(value):
    """Return a choice value that is already a utility class (or ``""``).

    Used by the tray/item design groups (``wrap``/``justify``/``align``/
    ``gap``/``shape``) whose stored values are the class names themselves.
    """
    return value or ""


_DESIGN_BUILDERS = {
    "size": build_size_css,
    "spacing": build_spacing_css,
    "border": build_border_css,
    "padding": build_padding_css,
    "margin": build_margin_css,
    "box": build_box_css,
    "typography": build_typography_css,
    "max_lines": build_line_clamp_css,
    "button_appearance": build_button_css,
    "table_appearance": build_table_css,
    "layout": build_layout_css,
    "columns": build_grid_css,
    "wrap": build_passthrough_css,
    "justify": build_passthrough_css,
    "align": build_passthrough_css,
    "gap": build_passthrough_css,
    "shape": build_passthrough_css,
    "scroll": build_passthrough_css,
}


def build_design_css(value):
    """Aggregate the CSS classes of a design block value into one string.

    Only the design groups present on the block are consulted, so this works
    for every design variant (``DesignBlock``, ``InlineDesignBlock``,
    ``TypographyDesignBlock``, ``SpacedDesignBlock`` and friends). Groups the
    block does not define (for example ``button_appearance`` on a text block)
    contribute nothing.
    """
    if not value:
        return ""
    return build_class(
        *(
            builder(value.get(key))
            for key, builder in _DESIGN_BUILDERS.items()
            if key in value
        ),
        build_responsive_css(value.get("responsive")),
    )
