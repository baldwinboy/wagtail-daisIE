"""Models for data-driven components."""

from __future__ import annotations

import json

from django.db import models
from django.utils.translation import gettext_lazy as _
from modelcluster.models import ClusterableModel
from wagtail import blocks
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.fields import StreamField

from ..base_blocks import ButtonAppearanceBlock, DesignBlock, LayoutBlock
from ..base_blocks.compact import DaisieStructBlock
from ..base_blocks.css import build_button_appearance_css
from ..base_blocks.design import TypographyDesignBlock
from ..choicelist import ChoiceList
from ..dynamic.feeds import (
    gap_choices,
    layout_choices,
    row_mode_choices,
    toggle_choices,
)
from ..dynamic.panels import FeedContextModelHelpPanel
from ..dynamic.registry import get_context_model_choices, get_filter_choices
from ..dynamic.values import stream_value
from ..icons.blocks import IconChooserBlock
from .blocks_data import ITEM_BLOCKS


FILTER_MENU_STYLE_CHOICES = ChoiceList(
    [
        ("dropdown", _("Dropdown")),
        ("modal", _("Modal")),
    ],
    "FILTER_MENU_STYLE_CHOICES",
)


class FeedFilterBlock(DaisieStructBlock):
    """Select, label and style one of the model's declared filters."""

    key = blocks.ChoiceBlock(choices=get_filter_choices, label=_("Filter"))
    label = blocks.CharBlock(
        max_length=255,
        required=False,
        blank=True,
        label=_("Label override"),
        help_text=_("Shown instead of the filter's default label."),
    )
    collapsed = blocks.BooleanBlock(default=False, required=False)
    container_design = DesignBlock(
        required=False,
        help_text=_("Design for the filter's wrapper."),
    )
    menu_item_design = DesignBlock(
        required=False,
        help_text=_("Additional design when shown inside the filter menu."),
    )
    button_appearance = ButtonAppearanceBlock(
        required=False,
        label=_("Filter buttons"),
        help_text=_("Used for choice and boolean filters."),
    )
    input_design = TypographyDesignBlock(
        required=False,
        help_text=_("Used for date, range and search filters."),
    )
    label_design = TypographyDesignBlock(
        required=False,
    )

    class Meta:
        icon = "sliders"
        label = _("Filter")
        collapsed = True
        form_layout = blocks.BlockGroup(
            children=[
                "key",
                "label",
                "collapsed",
            ],
            settings=[
                "container_design",
                "menu_item_design",
                "button_appearance",
                "input_design",
                "label_design",
            ],
            heading=_("Filter"),
        )


class FeedFilterMenuBlock(DaisieStructBlock):
    """Optional menu that contains the filters and the layout toggle."""

    enabled = blocks.BooleanBlock(
        default=False,
        required=False,
        label=_("Show filters in a menu"),
    )
    label = blocks.CharBlock(
        max_length=128,
        default="Filters",
        required=False,
        label=_("Trigger label"),
    )
    icon = IconChooserBlock(required=False)
    style = blocks.ChoiceBlock(
        choices=FILTER_MENU_STYLE_CHOICES,
        default="dropdown",
        required=False,
    )
    default_open = blocks.BooleanBlock(
        default=False,
        required=False,
        label=_("Open by default"),
    )
    include_layout_toggle = blocks.BooleanBlock(
        default=True,
        required=False,
        label=_("Include the layout toggle"),
    )
    trigger_appearance = ButtonAppearanceBlock(
        required=False,
        label=_("Trigger appearance"),
    )
    panel_design = DesignBlock(
        required=False,
        label=_("Menu panel design"),
    )
    container_design = DesignBlock(
        required=False,
        label=_("Menu container design"),
    )

    class Meta:
        icon = "sliders"
        label = _("Filter menu")
        collapsed = True
        form_layout = blocks.BlockGroup(
            children=[
                "enabled",
                "style",
                "label",
                "icon",
            ],
            settings=[
                "default_open",
                "include_layout_toggle",
                "trigger_appearance",
                "panel_design",
                "container_design",
            ],
            heading=_("Filter menu"),
        )


class Feed(ClusterableModel):
    """An admin-designed, filterable list of a context model."""

    title = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name=_("Title"),
        help_text=_(
            "Shown in the CMS and feed chooser. Defaults to the internal name "
            "when blank."
        ),
    )
    name = models.CharField(
        max_length=255,
        unique=True,
        verbose_name=_("Internal name"),
        help_text=_(
            "Unique identifier used in templates and feed blocks. Not shown to "
            "visitors."
        ),
    )
    context_model = models.CharField(
        max_length=64,
        choices=get_context_model_choices,
        verbose_name=_("Model"),
    )
    order_by = models.CharField(
        max_length=128,
        blank=True,
        default="-pk",
        verbose_name=_("Order by"),
        help_text=_("A model field, optionally prefixed with '-'."),
    )
    page_size = models.PositiveIntegerField(default=9, verbose_name=_("Items per page"))
    infinite = models.BooleanField(
        default=False,
        verbose_name=_("Infinite scroll"),
        help_text=_(
            "Load more as the visitor scrolls. Otherwise a Load more button is shown."
        ),
    )
    empty_message = models.CharField(
        max_length=255,
        blank=True,
        default="Nothing to show yet.",
        verbose_name=_("Empty message"),
    )
    layout = models.CharField(
        max_length=8, choices=layout_choices, default="grid", verbose_name=_("Layout")
    )
    layout_columns = models.PositiveSmallIntegerField(
        default=3,
        verbose_name=_("Grid columns"),
        help_text=_("Used by the grid layout (1-6)."),
    )
    layout_gap = models.CharField(
        max_length=8, choices=gap_choices, default="gap-4", verbose_name=_("Gap")
    )
    row_mode = models.CharField(
        max_length=8,
        choices=row_mode_choices,
        default="wrap",
        verbose_name=_("Row behaviour"),
        help_text=_("Used by the row layout."),
    )
    allow_layout_toggle = models.BooleanField(
        default=False, verbose_name=_("Let visitors switch layout")
    )
    toggle_layouts = models.CharField(
        max_length=16,
        blank=True,
        default="grid_list",
        choices=toggle_choices,
        verbose_name=_("Toggle options"),
    )
    filters = StreamField(
        [("filter", FeedFilterBlock())],
        blank=True,
        use_json_field=True,
        verbose_name=_("Filters"),
        help_text=_("Choose and order the filters to show."),
        collapsed=True,
    )
    filter_menu = StreamField(
        [("menu", FeedFilterMenuBlock())],
        blank=True,
        max_num=1,
        use_json_field=True,
        verbose_name=_("Filter menu"),
        help_text=_("Optionally place the filters and layout toggle in a menu."),
        collapsed=True,
    )
    filter_panel_design = StreamField(
        [("design", DesignBlock())],
        blank=True,
        max_num=1,
        use_json_field=True,
        verbose_name=_("Filter area design"),
        collapsed=True,
    )
    filter_layout = StreamField(
        [("layout", LayoutBlock())],
        blank=True,
        max_num=1,
        use_json_field=True,
        verbose_name=_("Filter controls layout"),
        collapsed=True,
    )
    layout_toggle_appearance = StreamField(
        [("appearance", ButtonAppearanceBlock())],
        blank=True,
        max_num=1,
        use_json_field=True,
        verbose_name=_("Layout toggle appearance"),
        collapsed=True,
    )
    item = StreamField(
        ITEM_BLOCKS,
        blank=True,
        use_json_field=True,
        verbose_name=_("Item design"),
        collapsed=True,
    )
    submit_appearance = StreamField(
        [("appearance", ButtonAppearanceBlock())],
        blank=True,
        max_num=1,
        use_json_field=True,
        verbose_name=_("Submit / Load more button"),
        collapsed=True,
    )

    panels = [
        FieldPanel(
            "title",
            attrs={"data-controller": "daisie-feed-title-slug"},
        ),
        FieldPanel(
            "name",
            attrs={"data-daisie-feed-title-slug-target": "name"},
        ),
        FieldPanel("context_model"),
        FeedContextModelHelpPanel(),
        MultiFieldPanel(
            [
                FieldPanel("order_by"),
                FieldPanel("page_size"),
                FieldPanel("infinite"),
                FieldPanel("empty_message"),
                FieldPanel("submit_appearance"),
            ],
            heading=_("Display"),
            classname="collapsed",
        ),
        MultiFieldPanel(
            [
                FieldPanel("layout"),
                FieldPanel("layout_gap"),
                FieldPanel(
                    "layout_columns",
                    attrs={
                        "data-w-rules-target": "show enable",
                        "data-w-rules": json.dumps(
                            {
                                "layout": ["grid"],
                                "toggle_layouts": ["grid_list", "grid_row"],
                            },
                        ),
                        "data-w-rules-match": "any",
                    },
                ),
                FieldPanel(
                    "row_mode",
                    attrs={
                        "data-w-rules-target": "show enable",
                        "data-w-rules": json.dumps(
                            {
                                "layout": ["row"],
                                "toggle_layouts": ["grid_row", "row_list"],
                            },
                        ),
                        "data-w-rules-match": "any",
                    },
                ),
                FieldPanel(
                    "allow_layout_toggle",
                    attrs={
                        "data-controller": "w-sync",
                        "data-w-sync-name-value": "allow-layout-toggle",
                        "data-w-sync-target-value": "#id_toggle_layouts",
                        "data-action": "change->w-sync#clear",
                    },
                ),
                FieldPanel(
                    "toggle_layouts",
                    attrs={
                        "data-w-rules-target": "show enable",
                        "data-w-rules": json.dumps(
                            {
                                "allow_layout_toggle": ["on"],
                            },
                        ),
                    },
                ),
            ],
            heading=_("Layout"),
            classname="collapsed",
            attrs={
                "data-controller": "w-rules",
                "data-action": "change->w-rules#resolve",
            },
        ),
        MultiFieldPanel(
            [
                FieldPanel("filters"),
                FieldPanel("filter_menu"),
                FieldPanel("filter_panel_design"),
                FieldPanel("filter_layout"),
                FieldPanel("layout_toggle_appearance"),
            ],
            heading=_("Filters"),
            classname="collapsed",
        ),
        FieldPanel("item"),
    ]

    class Meta:
        verbose_name = _("Feed")
        verbose_name_plural = _("Feeds")
        ordering = ["name"]

    def __str__(self):
        return self.title or self.name

    def clean(self):
        super().clean()
        from ..base_blocks.visibility import validate_visibility_stream

        validate_visibility_stream(self.item, _("Feed item design"))

    def get_submit_css(self):
        value = stream_value(self.submit_appearance)
        return build_button_appearance_css(value)
