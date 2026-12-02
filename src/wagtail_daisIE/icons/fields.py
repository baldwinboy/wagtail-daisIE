from django import forms

from .widgets import IconChooserWidget


class IconBlockField(forms.CharField):
    """Form field used by :class:`~wagtail_daisIE.icons.blocks.IconChooserBlock`."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_length", 255)
        kwargs.setdefault("widget", IconChooserWidget())
        super().__init__(*args, **kwargs)
