"""Admin registration for the people snippets."""

from wagtail.admin.panels import FieldPanel, InlinePanel
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from people.models import Person


class PersonSnippetViewSet(SnippetViewSet):
    model = Person
    ordering = "name"
    search_fields = ("name", "job_title")
    list_display = ("name", "job_title")
    inspect_view_enabled = True

    panels = [
        FieldPanel("name"),
        FieldPanel("job_title"),
        FieldPanel("introduction"),
        FieldPanel("image"),
        FieldPanel("location"),
        FieldPanel("body"),
        InlinePanel("social_links", heading="Social links", label="Link"),
    ]


class PeopleMenuGroup(SnippetViewSetGroup):
    menu_label = "People"
    menu_icon = "group"
    menu_order = 260
    items = (PersonSnippetViewSet,)


register_snippet(PeopleMenuGroup)
