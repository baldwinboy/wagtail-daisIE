"""DaisyUI-styled form builder for Wagtail form pages.

Adds DaisyUI classes to widgets and applies each field's per-field design.
"""

from __future__ import annotations

from django import forms
from django.core.exceptions import ImproperlyConfigured
from django.utils.module_loading import import_string
from django.utils.translation import gettext_lazy as _
from wagtail.contrib.forms.forms import FormBuilder

from ..context import get_current_form_context
from ..dynamic.querysets import call_with_request_page
from .fields import DaisieFileField, MultipleFileInput
from .registry import DISPLAY_ATTACHMENTS, DISPLAY_IMAGE, get_form_field_type
from .widgets_choice import DaisieCheckboxSelectMultiple, DaisieRadioSelect
from .widgets_file import AttachmentsFileInput, ImageFileInput


def _normalise_choices(raw):
    """Return ``[(value, label)]`` from strings, pairs or ``{value,label}``."""
    choices = []
    for item in raw or []:
        if isinstance(item, dict):
            value = item.get("value")
            choices.append((value, item.get("label", value)))
        elif isinstance(item, (list, tuple)) and len(item) == 2:
            choices.append((item[0], item[1]))
        else:
            choices.append((item, item))
    return choices


def _resolve_choices(spec, field):
    """Return options for a registered ``choices`` source, or ``None``.

    ``True`` reads the form field's own **Choices** box (with range expansion);
    a callable/dotted path is called with ``(field, form_context)`` and may
    return strings, ``(value, label)`` pairs or ``{value, label}`` mappings.
    """
    source = getattr(spec, "choices", False)
    if not source:
        return None
    if source is True:
        from ..blocks.inputs import _expand_option_ranges

        return [(value, value) for value in _expand_option_ranges(field.choices)]
    target = source
    if isinstance(source, str):
        try:
            target = import_string(source)
        except ImportError:
            return None
    if not callable(target):
        return None
    raw = call_with_request_page(target, field, get_current_form_context())
    return _normalise_choices(raw)


def _design_value(form_field, method, default=""):
    getter = getattr(form_field, method, None)
    return (getter() or default) if callable(getter) else default


def _upload_widget(spec):
    """Return the widget class to use for an upload field type."""
    if spec.display == DISPLAY_IMAGE:
        return ImageFileInput
    if spec.display == DISPLAY_ATTACHMENTS:
        return AttachmentsFileInput
    if spec.multiple:
        return MultipleFileInput
    return None


class DaisyUIFormBuilder(FormBuilder):
    """Adds DaisyUI classes and per-field design to Wagtail form fields."""

    def _styled(self, options, widget, css_class, attrs=None):
        if isinstance(widget, type):
            widget = widget()
        if attrs:
            widget.attrs.update(attrs)
        existing = widget.attrs.get("class", "")
        widget.attrs["class"] = f"{existing} {css_class}".strip()
        options["widget"] = widget
        return options

    @staticmethod
    def _apply_widget_attrs(widget, css_class, attrs):
        if attrs:
            widget.attrs.update(attrs)
        if css_class:
            existing = widget.attrs.get("class", "")
            widget.attrs["class"] = f"{existing} {css_class}".strip()

    def get_create_field_function(self, field_type):
        """Return the builder for a field type.

        Types registered in ``WAGTAIL_DAISIE_FORM_FIELD_TYPES`` are built from
        their configuration; everything else falls back to Wagtail's default
        ``create_<type>_field`` dispatch.
        """
        spec = get_form_field_type(field_type)
        if spec is None:
            return super().get_create_field_function(field_type)

        def create_field(field, options):
            options = dict(options)
            options.update(spec.options)
            resolved_choices = _resolve_choices(spec, field)
            if resolved_choices is not None:
                options["choices"] = resolved_choices
            if spec.widget is not None:
                self._styled(options, spec.widget, spec.css, spec.widget_attrs)
            builder = spec.field
            if builder is None and spec.is_upload:
                builder = DaisieFileField
                options.setdefault("multiple", spec.multiple)
                options["validators"] = [
                    *(options.get("validators") or []),
                    *spec.resolved_validators,
                ]
                options["collection_validators"] = spec.resolved_collection_validators
                widget_cls = _upload_widget(spec)
                if widget_cls is not None:
                    options.setdefault("widget", widget_cls)
            if builder is None:
                raise ImproperlyConfigured(
                    _(
                        "The %(type)r form field type is missing a 'field' entry "
                        "in WAGTAIL_DAISIE_FORM_FIELD_TYPES."
                    )
                    % {"type": spec.key}
                )
            if isinstance(builder, type):
                django_field = builder(**options)
            else:
                django_field = builder(field, options)
            if spec.widget is None and (spec.css or spec.widget_attrs):
                self._apply_widget_attrs(
                    django_field.widget, spec.css, spec.widget_attrs
                )
            return self._design(field, django_field)

        return create_field

    def _design(self, form_field, django_field):
        input_css = _design_value(form_field, "get_input_css")
        label_css = _design_value(form_field, "get_label_css")
        container_css = _design_value(form_field, "get_container_css")
        container_style = _design_value(form_field, "get_container_style")
        choice_options_css = _design_value(form_field, "get_choice_options_css")
        choice_options_style = _design_value(form_field, "get_choice_options_style")
        field_layout_context = {}
        get_field_layout_context = getattr(form_field, "get_field_layout_context", None)
        if callable(get_field_layout_context):
            field_layout_context = get_field_layout_context() or {}
        choice_options_context = {}
        get_choice_options_context = getattr(
            form_field, "get_choice_options_context", None
        )
        if callable(get_choice_options_context):
            choice_options_context = get_choice_options_context() or {}
        if input_css:
            widget = django_field.widget
            existing = widget.attrs.get("class", "")
            widget.attrs["class"] = f"{existing} {input_css}".strip()
        django_field.input_css = input_css
        django_field.label_css = label_css
        django_field.container_css = container_css
        django_field.container_style = container_style
        django_field.choice_options_css = choice_options_css
        django_field.choice_options_style = choice_options_style
        for key, value in field_layout_context.items():
            setattr(django_field, key, value)
        for key, value in choice_options_context.items():
            setattr(django_field.widget, key, value)
        if field_layout_context.get("field_label_hidden") and getattr(
            form_field, "label", ""
        ):
            widget = django_field.widget
            is_choice_group = (
                getattr(widget, "allow_multiple_selected", False)
                or getattr(widget, "input_type", "") == "radio"
            )
            if not is_choice_group:
                widget.attrs.setdefault("aria-label", str(form_field.label))
        get_widget_design = getattr(form_field, "get_widget_design", None)
        if callable(get_widget_design):
            design = get_widget_design()
            if design:
                django_field.widget.design = design
        return django_field

    def create_singleline_field(self, field, options):
        self._styled(options, forms.TextInput, "input w-full")
        return self._design(field, super().create_singleline_field(field, options))

    def create_multiline_field(self, field, options):
        self._styled(options, forms.Textarea, "textarea w-full")
        return self._design(field, super().create_multiline_field(field, options))

    def create_date_field(self, field, options):
        self._styled(options, forms.DateInput(attrs={"type": "date"}), "input w-full")
        return self._design(field, super().create_date_field(field, options))

    def create_datetime_field(self, field, options):
        self._styled(
            options,
            forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "input w-full",
        )
        return self._design(field, super().create_datetime_field(field, options))

    def create_email_field(self, field, options):
        self._styled(options, forms.EmailInput, "input w-full")
        return self._design(field, super().create_email_field(field, options))

    def create_url_field(self, field, options):
        self._styled(options, forms.URLInput, "input w-full")
        return self._design(field, super().create_url_field(field, options))

    def create_number_field(self, field, options):
        self._styled(options, forms.NumberInput, "input w-full")
        return self._design(field, super().create_number_field(field, options))

    def create_dropdown_field(self, field, options):
        self._styled(options, forms.Select, "select w-full")
        return self._design(field, super().create_dropdown_field(field, options))

    def create_multiselect_field(self, field, options):
        self._styled(options, forms.SelectMultiple, "select w-full")
        return self._design(field, super().create_multiselect_field(field, options))

    def create_radio_field(self, field, options):
        self._styled(options, DaisieRadioSelect, "radio")
        return self._design(field, super().create_radio_field(field, options))

    def create_checkboxes_field(self, field, options):
        self._styled(options, DaisieCheckboxSelectMultiple, "checkbox")
        return self._design(field, super().create_checkboxes_field(field, options))

    def create_checkbox_field(self, field, options):
        self._styled(options, forms.CheckboxInput, "checkbox")
        return self._design(field, super().create_checkbox_field(field, options))

    def create_hidden_field(self, field, options):
        return super().create_hidden_field(field, options)
