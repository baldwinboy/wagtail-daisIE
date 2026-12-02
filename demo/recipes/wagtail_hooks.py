"""Admin registration for the recipes snippet."""

from wagtail.admin.panels import (
    FieldPanel,
    HelpPanel,
    MultiFieldPanel,
    MultipleChooserPanel,
)
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet, SnippetViewSetGroup

from recipes.models import Recipe


class RecipeSnippetViewSet(SnippetViewSet):
    model = Recipe
    ordering = ("-date_published", "name")
    search_fields = ("name", "subtitle", "introduction")
    list_display = ("name", "date_published", "subtitle")
    inspect_view_enabled = True

    panels = [
        FieldPanel("name"),
        FieldPanel("date_published"),
        FieldPanel("subtitle", classname="title"),
        MultiFieldPanel(
            [
                HelpPanel("Keep the introduction, backstory and headline concise."),
                FieldPanel("introduction"),
                FieldPanel("backstory"),
                FieldPanel("recipe_headline"),
            ],
            heading="Preface",
        ),
        FieldPanel("body"),
        MultipleChooserPanel(
            "recipe_person_relationship",
            chooser_field_name="person",
            heading="Authors",
            label="Author",
            help_text="Select between one and three authors",
            panels=None,
            min_num=1,
            max_num=3,
        ),
    ]


class RecipeMenuGroup(SnippetViewSetGroup):
    menu_label = "Recipes"
    menu_icon = "list-ul"
    menu_order = 270
    items = (RecipeSnippetViewSet,)


register_snippet(RecipeMenuGroup)
