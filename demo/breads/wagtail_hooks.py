from base.filters import RevisionFilterSetMixin
from django.forms import CheckboxSelectMultiple, RadioSelect
from django_filters.filters import ModelChoiceFilter, ModelMultipleChoiceFilter
from wagtail.admin.filters import WagtailFilterSet
from wagtail.admin.panels import FieldPanel
from wagtail.admin.viewsets.model import ModelViewSet
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from breads.models import Bread, BreadIngredient, BreadSuggestion, BreadType, Country


class BreadIngredientFilterSet(RevisionFilterSetMixin, WagtailFilterSet):
    class Meta:
        model = BreadIngredient
        fields = {
            "live": ["exact"],
        }


class BreadIngredientSnippetViewSet(SnippetViewSet):
    model = BreadIngredient
    ordering = "name"
    search_fields = ("name",)
    filterset_class = BreadIngredientFilterSet
    inspect_view_enabled = True
    menu_order = 999  # will place it last.


class BreadTypeFilterSet(RevisionFilterSetMixin, WagtailFilterSet):
    class Meta:
        model = BreadType
        fields = []


class BreadTypeSnippetViewSet(SnippetViewSet):
    model = BreadType
    ordering = ("title",)
    search_fields = ("title",)
    filterset_class = BreadTypeFilterSet


class CountryModelViewSet(ModelViewSet):
    model = Country
    ordering = "title"
    search_fields = ("title",)
    icon = "globe"
    inspect_view_enabled = True
    sort_order_field = "sort_order"

    panels = [
        FieldPanel("title"),
    ]


class BreadFilterSet(WagtailFilterSet):
    """Filters whose querysets are resolved lazily, never at import time."""

    origin = ModelChoiceFilter(queryset=Country.objects.none(), widget=RadioSelect)
    bread_type = ModelMultipleChoiceFilter(
        queryset=BreadType.objects.none(),
        widget=CheckboxSelectMultiple,
    )
    ingredients = ModelMultipleChoiceFilter(
        queryset=BreadIngredient.objects.none(),
        widget=CheckboxSelectMultiple,
    )

    class Meta:
        model = Bread
        fields = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.filters["origin"].queryset = Country.objects.all()
        self.filters["bread_type"].queryset = BreadType.objects.all()
        self.filters["ingredients"].queryset = BreadIngredient.objects.all()


class BreadSnippetViewSet(SnippetViewSet):
    model = Bread
    ordering = ("-added_on", "name")
    search_fields = (
        "name",
        "description",
        "introduction",
        "body",
    )
    filterset_class = BreadFilterSet
    list_display = [
        "name",
        "origin",
        "bread_type",
        "added_on",
        "description",
        "ingredients",
        "is_available",
    ]

    panels = [
        FieldPanel("name"),
        FieldPanel("description"),
        FieldPanel("introduction"),
        FieldPanel("tags"),
        FieldPanel("image"),
        FieldPanel("origin"),
        FieldPanel("bread_type"),
        FieldPanel("ingredients"),
        FieldPanel("body"),
        FieldPanel("added_on"),
        FieldPanel("is_available"),
    ]


class BreadSuggestionSnippetViewSet(SnippetViewSet):
    model = BreadSuggestion
    ordering = (
        "-submitted_at",
        "title",
    )
    search_fields = (
        "title",
        "description",
        "tags",
    )
    list_display = ("title", "is_approved", "submitted_at")

    panels = [
        FieldPanel("title"),
        FieldPanel("description"),
        FieldPanel("tags"),
        FieldPanel("is_approved"),
    ]


# We want to group several snippets together in the admin menu.
# This is done by defining a SnippetViewSetGroup class that contains a list of
# SnippetViewSet classes.
# When using a SnippetViewSetGroup class to group several SnippetViewSet classes together,
# you only need to register the SnippetViewSetGroup class with Wagtail.
# No need to register the individual SnippetViewSet classes.
#
# See the documentation for SnippetViewSet for more details.
# https://docs.wagtail.org/en/stable/reference/viewsets.html#snippetviewsetgroup
class BreadMenuGroup(SnippetViewSetGroup):
    menu_label = "Breads"
    menu_icon = "suitcase"  # change as required
    menu_order = 200  # will put in 3rd place (000 being 1st, 100 2nd)
    items = (
        BreadSnippetViewSet,
        BreadIngredientSnippetViewSet,
        BreadTypeSnippetViewSet,
        CountryModelViewSet,
        BreadSuggestionSnippetViewSet,
    )


register_snippet(BreadMenuGroup)
