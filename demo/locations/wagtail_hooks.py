"""Admin registration for the locations snippets."""

from wagtail.admin.panels import FieldPanel, InlinePanel
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from locations.models import Location


class LocationSnippetViewSet(SnippetViewSet):
    model = Location
    ordering = "name"
    search_fields = ("name", "address")
    list_display = ("name", "address")
    inspect_view_enabled = True

    panels = [
        FieldPanel("name"),
        FieldPanel("introduction"),
        FieldPanel("image"),
        FieldPanel("body"),
        FieldPanel("address"),
        FieldPanel("lat_long"),
        InlinePanel("operating_days", heading="Hours of Operation", label="Day"),
    ]


class LocationMenuGroup(SnippetViewSetGroup):
    menu_label = "Locations"
    menu_icon = "site"
    menu_order = 250
    items = (LocationSnippetViewSet,)


register_snippet(LocationMenuGroup)
