"""Template tags powering the DaisyUI allauth UI."""

from __future__ import annotations

import logging

from django import template
from django.forms import (
    CheckboxInput,
    CheckboxSelectMultiple,
    ClearableFileInput,
    FileInput,
    RadioSelect,
    Select,
    SelectMultiple,
    Textarea,
)
from django.utils.html import format_html
from django.utils.safestring import mark_safe


register = template.Library()

logger = logging.getLogger(__name__)


def _widget_classes(widget):
    if isinstance(widget, (CheckboxInput, CheckboxSelectMultiple)):
        return "checkbox"
    if isinstance(widget, RadioSelect):
        return "radio"
    if isinstance(widget, (FileInput, ClearableFileInput)):
        return "file-input w-full validator"
    if isinstance(widget, Textarea):
        return "textarea w-full validator"
    if isinstance(widget, (Select, SelectMultiple)):
        return "select w-full validator"
    return "input w-full validator"


def _is_otp(field, presentation):
    if presentation == "otp":
        return True
    return field.field.widget.attrs.get("autocomplete") == "one-time-code"


def _otp_markup(field, attrs, size="", color="", joined=False):
    """Render a one-time-code field with the daisyUI ``otp`` component."""
    widget = field.field.widget
    raw_maxlength = widget.attrs.get("maxlength") or 6
    try:
        count = int(raw_maxlength)
    except (TypeError, ValueError):
        count = 6
    otp_attrs = {
        "inputmode": "numeric",
        "autocomplete": "one-time-code",
        "maxlength": count,
        "pattern": f"[0-9]{{{count}}}",
    }
    for key in ("form", "class", "aria-invalid", "aria-describedby"):
        if key in attrs:
            otp_attrs[key] = attrs[key]
    widget_html = field.as_widget(attrs=otp_attrs)
    classes = "otp"
    if joined:
        classes += " otp-joined"
    if size:
        classes += f" otp-{size}"
    if color:
        classes += f" otp-{color}"
    spans = mark_safe("".join("<span></span>" for _ in range(count)))  # noqa: S308
    return format_html('<div class="{}">{}{}</div>', classes, spans, widget_html)


@register.simple_tag
def daisie_form_field(
    field,
    unlabeled=False,
    field_css="",
    input_class="",
    input_container_class="",
    label_class="",
    help_class="",
    error_class="",
    field_layout_grid=False,
    form_id="",
    presentation="",
    otp_size="",
    otp_color="",
    otp_joined=False,
    label_html=None,
    help_html=None,
):
    widget = field.field.widget
    widget_css = _widget_classes(widget)
    errors = [str(error) for error in field.errors]
    label_content = label_html or field.label
    help_content = help_html or field.help_text
    field_id = field.id_for_label or field.auto_id

    attrs = {"class": widget_css}
    if form_id:
        attrs["form"] = form_id

    described_by = []
    if errors:
        attrs["aria-invalid"] = "true"
        if field_id:
            described_by.append(f"{field_id}-error")
    if help_content and field_id:
        described_by.append(f"{field_id}-help")
    if described_by:
        attrs["aria-describedby"] = " ".join(described_by)

    required = (
        ' <span class="text-error" aria-hidden="true">*</span>'
        if field.field.required
        else ""
    )

    # input part (checkbox)
    if isinstance(widget, CheckboxInput):
        attrs.setdefault("id", field_id)
        input_html = field.as_widget(attrs=attrs)
        # Control first, inline with the label text (daisyUI inline pattern).
        body_html = format_html(
            '<label class="label cursor-pointer justify-start leading-plain" for="{}">'
            '<span class="{}">{}</span>'
            '<span class="label-text">{}{}</span></label>',
            field_id,
            input_container_class,
            input_html,
            label_content,
            mark_safe(required),  # noqa: S308
        )
        input_html_part = format_html(
            '<div class="{}" data-daisie-field-part="input">{}</div>',
            input_container_class,
            body_html,
        )
        label_html_part = ""
    # input part (radio/checkboxes)
    elif isinstance(widget, (CheckboxSelectMultiple, RadioSelect)):
        attrs.setdefault("id", field_id)
        input_html = field.as_widget(attrs=attrs)

        fieldset_legend_html = format_html(
            '<legend class="fieldset-legend">{}{}</legend>',
            label_content,
            mark_safe(required),  # noqa: S308
        )
        fieldset_html = format_html(
            '<fieldset class="fieldset">{}{}</fieldset>',
            fieldset_legend_html,
            input_html,
        )
        input_html_part = format_html(
            '<div class="{}" data-daisie-field-part="input">{}</div>',
            input_container_class,
            fieldset_html,
        )
        label_html_part = ""
    else:
        # label part
        label_html_part = ""
        if not unlabeled and label_content:
            label_html_part = format_html(
                '<div class="{}" data-daisie-field-part="label">'
                '<label class="label" for="{}">{}{}</label></div>',
                label_class,
                field_id,
                label_content,
                mark_safe(required),  # noqa: S308
            )
        # input part
        if _is_otp(field, presentation):
            input_html = _otp_markup(
                field, attrs, size=otp_size, color=otp_color, joined=otp_joined
            )
        else:
            input_html = field.as_widget(attrs=attrs)
        input_html_part = format_html(
            '<div class="{}" data-daisie-field-part="input">{}</div>',
            input_container_class,
            input_html,
        )

    # help part
    help_html_part = ""
    if help_content:
        help_html_part = format_html(
            '<div class="{}" data-daisie-field-part="help">'
            '<p class="label" id="{}-help">{}</p></div>',
            help_class,
            field_id,
            help_content,
        )

    # error part
    error_html_part = ""
    if errors:
        error_html_part = format_html(
            '<div class="{}" data-daisie-field-part="error">'
            '<p class="validator-hint text-error" id="{}-error" role="alert">{}</p>'
            "</div>",
            error_class,
            field_id,
            " ".join(errors),
        )

    container_css = field_css or ""
    return format_html(
        '<div id="{}" class="{}" data-daisie-field>{}{}{}{}</div>',
        f"{field_id}_field_wrapper",
        container_css,
        label_html_part,
        input_html_part,
        help_html_part,
        error_html_part,
    )


@register.simple_tag(takes_context=True)
def daisie_auth_theme(context):
    """Return the theme allauth layouts should render with.

    Prefers any ``daisyui_theme`` already resolved into the context (including
    an active ``AllauthPageOverride`` theme), then falls back to the default.
    """
    theme = context.get("daisyui_theme")
    if theme is not None:
        return theme
    from ..models import DaisyUITheme

    try:
        return DaisyUITheme.objects.filter(default=True).first()
    except Exception:  # pragma: no cover - table may not exist
        return None


@register.inclusion_tag("wagtail_daisIE/allauth/page_body.html", takes_context=True)
def daisie_allauth_page(context, override=None, form=None):
    """Render an ``AllauthPageOverride`` body (or nothing when inactive).

    The body is rendered with the form, the body stream (for ``auth_form`` to
    find placed fields) and the page-design channels in context, so content
    blocks and ``auth_field`` blocks behave like a normal page.
    """
    request = context.get("request")
    if override is None:
        override = context.get("daisie_allauth_override")
    if form is None:
        form = context.get("form")
    if override is None:
        return {"override": None}
    from ..allauth_ui.blocks import ALLAUTH_FORM_ID
    from ..dynamic.resolvers import resolve_context_models

    data = {
        "override": override,
        "form": form,
        "request": request,
        "form_id": ALLAUTH_FORM_ID,
        "body": override.body,
        "page_background_css": override.get_background_css(),
        "container": override.get_page_design_css().get("container", ""),
        "form_layout_css": override.get_form_layout_css(),
    }
    # Expose configured context models so ``{{ … }}`` values resolve in the
    # override body and in markup labels/help text.
    try:
        data.update(resolve_context_models(request))
    except Exception:  # pragma: no cover - never break account rendering
        logger.debug("Could not resolve context models for allauth page", exc_info=True)
    return data
