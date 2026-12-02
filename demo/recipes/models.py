from base.detail_page_mixins import DetailIndexPageMixin, DetailPageMixin
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.utils.translation import gettext as _
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import (
    FieldPanel,
    MultiFieldPanel,
)
from wagtail.fields import RichTextField, StreamField
from wagtail.models import Orderable
from wagtail.search import index

from wagtail_daisIE.blocks.content import ContentBlock
from wagtail_daisIE.detail_pages.models import (
    GeneratedPagesIndexPage,
    ModelDetailTemplate,
)
from wagtail_daisIE.pages import StyledPageMixin


class RecipePersonRelationship(Orderable, models.Model):
    """
    This defines the relationship between the `Person` within the `base`
    app and the RecipePage below. This allows people to be added to a RecipePage.

    We have created a two way relationship between RecipePage and Person using
    the ParentalKey and ForeignKey
    """

    page = ParentalKey(
        "recipes.Recipe",
        related_name="recipe_person_relationship",
        on_delete=models.CASCADE,
    )
    person = models.ForeignKey(
        "people.Person",
        related_name="person_recipe_relationship",
        on_delete=models.CASCADE,
    )
    panels = [FieldPanel("person")]


class Recipe(ClusterableModel):
    """A recipe; step-by-step instructions live in ``body``."""

    name = models.CharField(max_length=255)
    date_published = models.DateField("Date article published", blank=True, null=True)
    subtitle = models.CharField(blank=True, max_length=255)
    introduction = models.TextField(blank=True, max_length=500)
    backstory = StreamField(
        ContentBlock(),
        blank=True,
        use_json_field=True,
        help_text="Use only a minimum number of headings and large blocks.",
    )
    recipe_headline = RichTextField(
        blank=True, max_length=120, features=["bold", "italic", "link"]
    )
    body = StreamField(
        ContentBlock(),
        blank=True,
        use_json_field=True,
        help_text="The recipe's step-by-step instructions.",
    )
    detail_pages = GenericRelation(
        "recipes.RecipeDetailPage",
        content_type_field="source_content_type",
        object_id_field="source_object_id",
        related_query_name="recipe_detail_pages",
    )

    search_fields = [
        index.SearchField("name"),
        index.SearchField("backstory"),
        index.SearchField("body"),
    ]

    class Meta:
        ordering = ["-date_published"]
        verbose_name = "recipe"
        verbose_name_plural = "recipes"

    def __str__(self):
        return self.name

    def authors(self):
        return [
            n.person
            for n in self.recipe_person_relationship.select_related("person")
        ]

    def get_absolute_url(self):
        page = self.detail_pages.filter(live=True).first()
        if page is not None:
            return page.get_url()
        return f"/recipes/#recipe-{self.pk}"


class RecipesIndexPage(DetailIndexPageMixin):
    introduction = models.TextField(help_text="Text to describe the page", blank=True)

    subpage_types = ["recipes.RecipeGeneratedPagesIndexPage"]
    parent_page_types = ["base.HomePage"]
    max_count = 1
    content_panels = StyledPageMixin.content_panels + [
        MultiFieldPanel(
            [FieldPanel("introduction")],
            heading=_("Promo"),
            classname="collapsed",
        ),
    ]


class RecipeGeneratedPagesIndexPage(GeneratedPagesIndexPage):
    parent_page_types = ["recipes.RecipesIndexPage"]
    subpage_types = ["recipes.RecipeDetailPage"]


class RecipeDetailTemplate(ModelDetailTemplate):
    template = "recipes/recipe_detail_template.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = []


class RecipeDetailPage(DetailPageMixin):
    template = "recipes/recipe_detail_page.html"
    parent_page_types = ["recipes.RecipeGeneratedPagesIndexPage"]
    subpage_types = []
