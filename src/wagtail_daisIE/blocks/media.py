import logging

from django.utils.translation import gettext_lazy as _
from wagtail import blocks
from wagtail.images.blocks import ImageBlock as WagtailImageBlock
from wagtail.images.models import Image

from ..choicelist import ChoiceList
from ..dynamic.resolvers import resolve_object, url_for_object
from .base import ThemedMediaBlock


logger = logging.getLogger(__name__)


IMAGE_SOURCE_CHOICES = ChoiceList(
    [
        ("static", _("Static image")),
        ("dynamic", _("From context")),
    ],
    "IMAGE_SOURCE_CHOICES",
)


def _image_alt(value):
    if value is None or isinstance(value, str):
        return ""
    return (
        getattr(value, "alt", "")
        or getattr(value, "title", "")
        or getattr(value, "name", "")
        or ""
    )


class InlineImageBlock(ThemedMediaBlock):
    image = WagtailImageBlock(required=True)

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        design = (value or {}).get("design") or {}
        size = design.get("size") or {}
        width = (size.get("width") or {}).get("width") or size.get("size")
        height = (size.get("height") or {}).get("height") or size.get("size")
        defaults = []
        if not width:
            defaults.append("w-auto")
        if not height:
            defaults.append("h-16")
        context["marquee_image_default_css"] = " ".join(defaults)
        return context

    class Meta:
        icon = "image"
        group = _("Media")
        collapsed = True
        template = "wagtail_daisIE/blocks/inline_image.html"
        form_layout = blocks.BlockGroup(
            children=["image"],
            settings=["design", "audience"],
        )


class ImageBlock(ThemedMediaBlock):
    image = WagtailImageBlock(
        required=False,
        help_text=_("Image to display (when the source is a static image)."),
    )
    image_source = blocks.ChoiceBlock(
        choices=IMAGE_SOURCE_CHOICES,
        default="static",
        required=False,
    )
    image_expression = blocks.CharBlock(
        required=False,
        blank=True,
        help_text=_("e.g. {{ user.profile.image }}"),
    )
    caption = blocks.CharBlock(
        max_length=255,
        blank=True,
        required=False,
        help_text=_("Optional caption shown beneath the image."),
    )
    attribution = blocks.CharBlock(
        max_length=255,
        blank=True,
        required=False,
        help_text=_("Optional attribution or credit for the image."),
    )
    rendition = blocks.CharBlock(
        required=False,
        blank=True,
        help_text=_('Wagtail rendition spec, e.g. "fill-180x180-c100".'),
    )

    def _rendition_for(self, image, spec):
        try:
            return image.get_rendition(spec or "width-1200")
        except Exception:
            logger.warning("Invalid rendition %r; falling back", spec, exc_info=True)
            return image.get_rendition("width-1200")

    def get_context(self, value, parent_context=None):
        context = super().get_context(value, parent_context)
        value = value or {}
        context["resolved_image"] = None
        context["resolved_image_url"] = ""
        context["resolved_image_alt"] = ""
        context["resolved_rendition"] = None
        if (value.get("image_source") or "static") == "dynamic":
            obj = resolve_object(value.get("image_expression"), context)
            if isinstance(obj, Image):
                context["resolved_image"] = obj
                context["resolved_rendition"] = self._rendition_for(
                    obj, value.get("rendition")
                )
            elif obj is not None:
                context["resolved_image_url"] = url_for_object(obj)
                context["resolved_image_alt"] = _image_alt(obj)
        elif value.get("image"):
            context["resolved_rendition"] = self._rendition_for(
                value["image"], value.get("rendition")
            )
        return context

    class Meta:
        icon = "image"
        group = _("Media")
        collapsed = True
        form_attrs = {"data-controller": "daisie-image-block"}
        template = "wagtail_daisIE/blocks/image.html"
        form_layout = blocks.BlockGroup(
            children=["image", "image_source", "image_expression", "rendition"],
            settings=["design", "audience", "caption", "attribution"],
        )


class EmbedBlock(ThemedMediaBlock):
    """
    A block that renders a Wagtail embed (video, etc.) inside a DaisyUI
    themed container. The URL is stored as a struct field alongside the
    ThemedMediaBlock styling settings.
    """

    url = blocks.URLBlock(
        label=_("Embed URL"),
        help_text=_("Paste the URL of the media you want to embed."),
        required=False,
    )

    def get_context(self, value, parent_context=None):
        from wagtail.embeds.format import embed_to_frontend_html

        context = super().get_context(value, parent_context)
        url = (value or {}).get("url", "")
        embed_html = ""
        if url:
            try:
                embed_html = embed_to_frontend_html(url)
            except Exception:
                embed_html = ""
        context["embed_html"] = embed_html
        return context

    def to_python(self, value):
        if isinstance(value, str):
            value = {"url": value}
        elif hasattr(value, "url"):
            value = {"url": value.url}
        return super().to_python(value)

    class Meta:
        icon = "media"
        group = _("Media")
        collapsed = True
        template = "wagtail_daisIE/blocks/embed.html"
        form_layout = blocks.BlockGroup(
            children=["url"],
            settings=["design", "audience"],
        )
