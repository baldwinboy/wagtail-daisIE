import re

from types import SimpleNamespace

import pytest

from wagtail_daisIE.base_blocks import LinkDestinationBlock
from wagtail_daisIE.base_blocks.css import (
    build_border_css,
    build_design_css,
    build_line_clamp_css,
    build_margin_css,
    build_size_css,
    build_typography_css,
    merge_block_css,
)
from wagtail_daisIE.base_blocks.link import link_is_active, link_url
from wagtail_daisIE.base_blocks.utils import build_class
from wagtail_daisIE.blocks.accordion import AccordionBlock
from wagtail_daisIE.blocks.link import ButtonBlock, LabelLinkBlock


# Rendering blocks runs ``{% daisie_markup %}``, which resolves the current
# site from the database, so the render test needs database access.
pytestmark = pytest.mark.django_db


class TestBuildClass:
    def test_joins_and_skips_empty_values(self):
        assert build_class("bg-primary", "p-4", "rounded-lg") == (
            "bg-primary p-4 rounded-lg"
        )
        assert build_class("bg-primary", "", None, "p-4") == "bg-primary p-4"


class TestMergeBlockCss:
    def test_prepends_inherited_and_handles_missing(self):
        assert merge_block_css({"block_css": "font-body"}, "p-4") == "font-body p-4"
        # ``parent_context or {}`` is the root case: no channels at all.
        assert merge_block_css(None, "p-4") == "p-4"
        assert merge_block_css({}, "p-4") == "p-4"
        assert merge_block_css({"block_css": ""}, "p-4") == "p-4"


class TestBuildTypographyCss:
    def test_font_family_prefixing(self):
        assert build_typography_css({"font_family": "heading"}) == "font-heading"
        assert build_typography_css({"font_family": "font-body"}) == "font-body"


class TestAutoSpacingCss:
    def test_prefixed_margin_autos(self):
        assert (
            build_margin_css(
                {
                    "all_margins": "m-auto",
                    "top": "mt-auto",
                    "right": "mr-auto",
                    "bottom": "mb-auto",
                    "left": "ml-auto",
                }
            )
            == "m-auto mt-auto mr-auto mb-auto ml-auto"
        )

    def test_legacy_bare_margin_autos_are_prefixed(self):
        css = build_margin_css({"right": "auto", "left": "auto"})
        assert css.split() == ["mr-auto", "ml-auto"]
        assert "auto auto" not in css

    def test_prefixed_size_autos(self):
        assert (
            build_size_css(
                {
                    "size": "size-auto",
                    "width": {
                        "width": "w-auto",
                        "min_width": "min-w-auto",
                        "max_width": "max-w-auto",
                    },
                    "height": {
                        "height": "h-auto",
                        "min_height": "min-h-auto",
                        "max_height": "max-h-auto",
                    },
                }
            )
            == "size-auto w-auto min-w-auto h-auto min-h-auto"
        )

    def test_legacy_bare_size_autos_are_prefixed(self):
        assert (
            build_size_css(
                {
                    "size": "auto",
                    "width": {"width": "auto", "min_width": "auto"},
                    "height": {"height": "auto", "min_height": "auto"},
                }
            )
            == "size-auto w-auto min-w-auto h-auto min-h-auto"
        )

    def test_max_width_and_height_never_emit_auto(self):
        assert (
            build_size_css(
                {
                    "width": {"max_width": "auto"},
                    "height": {"max_height": "auto"},
                }
            )
            == ""
        )

    def test_scroll_is_emitted_from_the_size_block(self):
        assert build_size_css({"scroll": "overflow-y-auto"}) == "overflow-y-auto"


class TestMediaAspectCss:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("video", "aspect-video"),
            ("square", "aspect-square"),
            ("auto", "aspect-auto"),
            ("16:9", "aspect-[16/9]"),
            ("aspect-video", "aspect-video"),
        ],
    )
    def test_aspect_values_map_to_tailwind_classes(self, value, expected):
        assert build_size_css({"aspect": value}) == expected

    def test_invalid_aspect_is_ignored(self):
        assert build_size_css({"aspect": "banana"}) == ""

    def test_design_css_includes_media_aspect(self):
        assert build_design_css({"size": {"aspect": "video"}}) == "aspect-video"


class TestBlockSizeScroll:
    def test_only_block_size_blocks_expose_scroll(self):
        from wagtail_daisIE.base_blocks.size import (
            BlockSizeBlock,
            InlineSizeBlock,
            MediaSizeBlock,
        )

        assert "scroll" in BlockSizeBlock().child_blocks
        assert "scroll" not in InlineSizeBlock().child_blocks
        assert "scroll" not in MediaSizeBlock().child_blocks


class TestBuildDesignCss:
    def test_aggregates_known_groups(self):
        css = build_design_css(
            {
                "typography": {"text_color": "text-base-content"},
                "padding": {"all_padding": "p-4"},
            }
        )
        assert "text-base-content" in css
        assert "p-4" in css

    def test_size_scroll_is_aggregated(self):
        assert (
            "overflow-y-auto"
            in build_design_css({"size": {"scroll": "overflow-y-auto"}}).split()
        )

    def test_button_appearance_controls_the_btn_class(self):
        """``btn`` comes from the appearance group, never from typography."""
        without = build_design_css({"typography": {"text_color": "text-base-content"}})
        assert "btn" not in without.split()
        with_appearance = build_design_css(
            {"button_appearance": {"normal": {}, "hover": {}, "active": {}}}
        )
        assert "btn" in with_appearance.split()

    def test_border_width(self):
        assert (
            build_border_css(
                {
                    "border_width": None,
                    "border_color": "border-primary-content",
                    "border_style": "solid",
                }
            )
            == ""
        )
        assert "border" in build_border_css({"border_width": 1}).split()

    def test_border_style_is_rendered_as_a_utility(self):
        assert build_border_css(
            {"border_width": 2, "border_style": "solid"}
        ).split() == ["border-2", "border-solid"]
        assert build_border_css(
            {"border_width": 1, "border_style": "border-dashed"}
        ).split() == ["border", "border-dashed"]


class TestLinkUrl:
    def test_stream_value_legacy_dicts_and_active(self):
        value = LinkDestinationBlock().to_python(
            [{"type": "link_url", "value": "https://example.com"}]
        )
        assert link_url(value) == "https://example.com"
        assert link_url({"link_url": "https://example.com"}) == "https://example.com"
        assert link_url({"link_email": "a@b.com"}) == "mailto:a@b.com"
        assert link_url({"link_phone": "+123"}) == "tel:+123"

        class FakePage:
            url_path = "/blog/"

        request = type("R", (), {"path": "/blog/x/"})()
        assert link_is_active({"link_page": FakePage()}, request) is True


class TestAccordion:
    def test_radio_group_scoped_to_the_accordion(self):
        def _value(labels):
            return {
                "items": [
                    {"heading": {"text": label}, "content": [], "collapsed": True}
                    for label in labels
                ],
                "design": {},
                "audience": {},
            }

        block = AccordionBlock()
        # ``block`` is supplied by the page template loop in real rendering.
        html_a = block.render(
            block.to_python(_value(["A", "B"])),
            context={"block": SimpleNamespace(id="a")},
        )
        html_b = block.render(
            block.to_python(_value(["C"])),
            context={"block": SimpleNamespace(id="b")},
        )

        names_a = re.findall(r'name="(accordion-[^"]+)"', html_a)
        names_b = re.findall(r'name="(accordion-[^"]+)"', html_b)

        assert names_a == ["accordion-a", "accordion-a"]  # items share one group
        assert names_b == ["accordion-b"]  # different accordion, different group
        assert names_a[0] != names_b[0]  # the cross-accordion bug is fixed


def _icon_link_value(*, text="", label="", icon="wagtail:home", icon_after=True):
    return {
        "text": text,
        "label": label,
        "icon": icon,
        "icon_after": icon_after,
        "destination": [{"type": "link_url", "value": "/home"}],
        "open_in_new_tab": False,
        "design": {},
        "audience": {},
    }


class TestIconOnlyControls:
    def test_label_link_icon_only_has_accessible_label(self):
        block = LabelLinkBlock()
        html = block.render(block.to_python(_icon_link_value(label="Home")))
        anchor = re.search(r"<a[^>]*>", html)
        assert anchor is not None
        assert "<svg" in html
        assert 'aria-hidden="true"' in html
        assert 'aria-label="Home"' in anchor.group(0)
        assert "inline-flex" in anchor.group(0)
        assert "items-center" in anchor.group(0)
        assert "justify-center" in anchor.group(0)

    def test_label_link_text_and_icon_is_unchanged(self):
        block = LabelLinkBlock()
        html = block.render(
            block.to_python(_icon_link_value(text="Home", label="Ignored"))
        )
        anchor = re.search(r"<a[^>]*>", html)
        assert anchor is not None
        assert "Home" in html
        assert "<svg" in html
        assert "aria-label" not in anchor.group(0)
        assert "inline-flex" not in anchor.group(0)

    def test_button_icon_only_has_accessible_label(self):
        block = ButtonBlock()
        html = block.render(block.to_python(_icon_link_value(label="Run")))
        anchor = re.search(r"<a[^>]*>", html)
        assert anchor is not None
        assert "<svg" in html
        assert 'aria-label="Run"' in anchor.group(0)
        assert "inline-flex" in anchor.group(0)

    def test_action_button_icon_only_has_accessible_label(self):
        from wagtail_daisIE.dynamic.action_blocks import ActionButtonBlock

        block = ActionButtonBlock()
        value = block.to_python(
            {
                "text": "",
                "label": "Run action",
                "icon": "wagtail:home",
                "icon_after": True,
                "design": {},
                "audience": {},
            }
        )
        html = block.render(value)
        button = re.search(r"<button[^>]*>", html)
        assert button is not None
        assert "<svg" in html
        assert 'aria-label="Run action"' in button.group(0)
        assert "inline-flex" in button.group(0)
        assert "items-center" in button.group(0)
        assert "justify-center" in button.group(0)


class TestReusableBlock:
    def test_reusable_content_gets_page_channel_but_not_wrapper_design(self):
        from wagtail_daisIE.blocks.reusable import ReusableBlockBlock
        from wagtail_daisIE.models import ReusableBlock

        reusable = ReusableBlock.objects.create(name="promo")
        reusable.content = [
            {
                "type": "text",
                "value": {
                    "text": "Hello",
                    "design": {"typography": {"text_color": "text-primary"}},
                    "audience": {},
                },
            }
        ]
        reusable.save()

        block = ReusableBlockBlock()
        value = block.to_python(
            {
                "reusable": reusable.pk,
                "design": {"padding": {"all_padding": "p-8"}},
                "audience": {},
            }
        )
        html = block.render(
            value,
            context={"container_css": "p-4", "menu_default_css": "font-body"},
        )
        assert "Hello" in html
        assert "text-primary" in html  # the saved block's own design

        wrapper = re.search(r'<div class="([^"]*)"', html)
        nested = re.search(r'<span class="([^"]*)"', html)
        assert wrapper is not None and nested is not None
        # The wrapper keeps the page channel and its own design.
        assert {"p-4", "p-8"} <= set(wrapper.group(1).split())
        # Neither the wrapper design nor menu defaults reach its content.
        assert "p-8" not in nested.group(1).split()
        assert "font-body" in wrapper.group(1).split()
        assert "font-body" not in nested.group(1).split()

    def test_reusable_container_content_uses_page_channel_only(self):
        from wagtail_daisIE.blocks.reusable import ReusableBlockBlock
        from wagtail_daisIE.models import ReusableBlock

        reusable = ReusableBlock.objects.create(name="promo-section")
        reusable.content = [
            {
                "type": "accordion",
                "value": {
                    "items": [],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            }
        ]
        reusable.save()

        block = ReusableBlockBlock()
        value = block.to_python(
            {
                "reusable": reusable.pk,
                "design": {"padding": {"all_padding": "p-8"}},
                "audience": {},
            }
        )
        html = block.render(value, context={"container_css": "p-4"})

        divs = re.findall(r'<div class="([^"]*)"', html)
        assert len(divs) == 2
        wrapper, accordion = divs
        assert {"p-4", "p-8"} <= set(wrapper.split())
        assert "p-4" in accordion.split()
        assert "p-8" not in accordion.split()

    def test_missing_snippet_renders_nothing(self):
        from wagtail_daisIE.blocks.reusable import ReusableBlockBlock

        block = ReusableBlockBlock()
        value = block.to_python({"reusable": None, "design": {}, "audience": {}})
        assert block.render(value, context={}).strip() == ""


class TestInputWidgetDesign:
    def test_file_block_renders_tray_and_item_design(self):
        from wagtail_daisIE.blocks.inputs import FileInputBlock

        block = FileInputBlock()
        value = block.to_python(
            {
                "label": "Files",
                "name": "files",
                "display": "attachments",
                "multiple": True,
                "render": "thumbnail",
                "fallback": "icon",
                "accept": "",
                "color": "",
                "size": "",
                "helper_text": "",
                "tray_design": {"layout": "row", "gap": "gap-2", "wrap": "flex-wrap"},
                "item_design": {"shape": "rounded-full"},
                "design": {},
                "audience": {},
            }
        )
        html = block.render(value, context={})
        assert "data-daisie-file-attachments" in html
        assert "data-daisie-file-template" in html
        assert "gap-2" in html
        assert "rounded-full" in html

    def test_autocomplete_block_renders_tray_and_token_design(self):
        from wagtail_daisIE.blocks.inputs import AutocompleteSelectMultipleBlock

        block = AutocompleteSelectMultipleBlock()
        value = block.to_python(
            {
                "label": "Tags",
                "name": "tags",
                "options_source": "",
                "options": "a,b",
                "selected": "",
                "value_field": "pk",
                "label_field": "__str__",
                "placeholder": "",
                "color": "",
                "size": "",
                "required": False,
                "helper_text": "",
                "error_text": "",
                "tray_design": {"justify": "justify-center"},
                "item_design": {"shape": "rounded-full"},
                "design": {},
                "audience": {},
            }
        )
        html = block.render(value, context={})
        assert "data-daisyui-autocomplete-token" in html
        assert "justify-center" in html
        assert "rounded-full" in html


class TestTypographyTruncation:
    def test_line_clamp_is_built_from_design(self):
        assert build_line_clamp_css(2) == "line-clamp-2"
        assert build_line_clamp_css(None) == ""
        assert (
            "line-clamp-2"
            in build_design_css({"typography": {}, "max_lines": 2}).split()
        )

    def test_text_block_inherits_design_line_clamp(self):
        from wagtail_daisIE.blocks.inline import InlineTextBlock

        block = InlineTextBlock()
        context = block.get_context(
            {
                "text": "A long line",
                "design": {"typography": {}, "max_lines": 2},
                "audience": {},
            },
            {"request": None},
        )
        assert "line-clamp-2" in context["block_css"].split()

    def test_text_block_without_line_clamp_is_unchanged(self):
        from wagtail_daisIE.blocks.inline import InlineTextBlock

        block = InlineTextBlock()
        context = block.get_context(
            {
                "text": "A long line",
                "design": {"typography": {}},
                "audience": {},
            },
            {"request": None},
        )
        assert "line-clamp-2" not in context["block_css"].split()


class TestTagBadgeListBlock:
    def _value(self, **overrides):
        value = {
            "source": "peer.tags",
            "max_items": 2,
            "show_overflow": True,
            "color": "badge-primary",
            "style": "",
            "size": "",
            "empty_text": "",
            "design": {},
            "audience": {},
        }
        value.update(overrides)
        return value

    def test_renders_limited_badges_and_overflow(self):
        from wagtail_daisIE.blocks.display import TagBadgeListBlock

        block = TagBadgeListBlock()
        html = block.render(
            block.to_python(self._value()),
            context={"peer": SimpleNamespace(tags=["one", "two", "three"])},
        )
        assert ">one<" in html
        assert ">two<" in html
        assert ">three<" not in html
        assert ">+1<" in html

    def test_empty_manager_renders_empty(self):
        from wagtail_daisIE.blocks.display import TagBadgeListBlock

        class Manager:
            def all(self):
                return []

            def __str__(self):
                return "peers.PeerProfile.None"

        block = TagBadgeListBlock()
        html = block.render(
            block.to_python(self._value()),
            context={"peer": SimpleNamespace(tags=Manager())},
        )
        assert html.strip() == ""
        assert "peers.PeerProfile.None" not in html

    def test_empty_text_renders_when_empty(self):
        from wagtail_daisIE.blocks.display import TagBadgeListBlock

        block = TagBadgeListBlock()
        html = block.render(
            block.to_python(self._value(empty_text="No tags yet")),
            context={"peer": SimpleNamespace(tags=[])},
        )
        assert "No tags yet" in html
