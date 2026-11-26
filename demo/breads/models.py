from base.detail_page_mixins import DetailIndexPageMixin, DetailPageMixin
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.utils.translation import gettext_lazy as _
from modelcluster.fields import ParentalKey, ParentalManyToManyField
from taggit.managers import TaggableManager
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.fields import StreamField
from wagtail.models import DraftStateMixin, Orderable, RevisionMixin

from wagtail_daisIE.blocks.content import ContentBlock
from wagtail_daisIE.detail_pages.models import (
    GeneratedPagesIndexPage,
    ModelDetailTemplate,
)
from wagtail_daisIE.forms.fields import DaisieFormField
from wagtail_daisIE.forms.models import DaisieFormPage
from wagtail_daisIE.pages import StyledPageMixin


class Country(models.Model):
    """
    A Django model to store set of countries of origin.
    It is made accessible in the Wagtail admin interface through the CountrySnippetViewSet
    class in wagtail_hooks.py. This allows us to customize the admin interface for this snippet.
    In the BreadPage model you'll see we use a ForeignKey to create the relationship between
    Country and BreadPage. This allows a single relationship (e.g only one
    Country can be added) that is one-way (e.g. Country will have no way to
    access related BreadPage objects).
    """

    title = models.CharField(max_length=100)
    sort_order = models.IntegerField(null=True, blank=True, db_index=True)

    class Meta:
        verbose_name = "country of origin"
        verbose_name_plural = "countries of origin"

    def __str__(self):
        return self.title


class BreadIngredient(Orderable, DraftStateMixin, RevisionMixin, models.Model):
    """
    A Django model to store a single ingredient.
    It is made accessible in the Wagtail admin interface through the BreadIngredientSnippetViewSet
    class in wagtail_hooks.py. This allows us to customize the admin interface for this snippet.
    We use a piece of functionality available to Wagtail called the ParentalManyToManyField on the BreadPage
    model to display this. The Wagtail Docs give a slightly more detailed example
    https://docs.wagtail.org/en/stable/getting_started/tutorial.html#categories
    """

    name = models.CharField(max_length=255)

    revisions = GenericRelation(
        "wagtailcore.Revision",
        content_type_field="base_content_type",
        object_id_field="object_id",
        related_query_name="bread_ingredient",
        for_concrete_model=False,
    )

    class Meta:
        verbose_name = "bread ingredient"
        verbose_name_plural = "bread ingredients"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class BreadType(RevisionMixin, models.Model):
    """
    A Django model to define the bread type
    It is made accessible in the Wagtail admin interface through the BreadTypeSnippetViewSet
    class in wagtail_hooks.py. This allows us to customize the admin interface for this snippet.
    In the BreadPage model you'll see we use a ForeignKey
    to create the relationship between BreadType and BreadPage. This allows a
    single relationship (e.g only one BreadType can be added) that is one-way
    (e.g. BreadType will have no way to access related BreadPage objects)
    """

    title = models.CharField(max_length=255)

    revisions = GenericRelation(
        "wagtailcore.Revision",
        content_type_field="base_content_type",
        object_id_field="object_id",
        related_query_name="bread_type",
        for_concrete_model=False,
    )

    class Meta:
        verbose_name = "bread type"
        verbose_name_plural = "bread types"

    def __str__(self):
        return self.title


class Bread(models.Model):
    """A loaf: listed by a Feed, dated by a Calendar, added to a basket."""

    name = models.CharField("Name", max_length=255)
    description = models.TextField("Description", blank=True)
    introduction = models.TextField(blank=True)
    tags = TaggableManager("Tags", blank=True)
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    origin = models.ForeignKey(
        "breads.Country",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    bread_type = models.ForeignKey(
        "breads.BreadType",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    ingredients = ParentalManyToManyField("BreadIngredient", blank=True)
    body = StreamField(ContentBlock(), blank=True, use_json_field=True)
    added_on = models.DateField("Added on")
    is_available = models.BooleanField("Available", default=True)
    detail_pages = GenericRelation(
        "breads.BreadDetailPage",
        content_type_field="source_content_type",
        object_id_field="source_object_id",
        related_query_name="bread_detail_pages",
    )

    class Meta:
        verbose_name = "bread"
        verbose_name_plural = "breads"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        page = self.detail_pages.filter(live=True).first()
        return page.get_url() if page is not None else f"/breads/#bread-{self.pk}"

    @property
    def ordered_ingredients(self):
        return self.ingredients.order_by("sort_order", "name")


class BreadsIndexPage(DetailIndexPageMixin):
    """Navigable bread listing; holds the breads Feed block."""

    introduction = models.TextField(help_text="Text to describe the page", blank=True)
    parent_page_types = ["base.HomePage"]
    subpage_types = ["breads.BreadGeneratedPagesIndexPage"]
    max_count = 1
    content_panels = StyledPageMixin.content_panels + [
        MultiFieldPanel(
            [FieldPanel("introduction")],
            heading=_("Promo"),
            classname="collapsed",
        ),
    ]


class BreadGeneratedPagesIndexPage(GeneratedPagesIndexPage):
    parent_page_types = ["breads.BreadsIndexPage"]
    subpage_types = ["breads.BreadDetailPage"]


class BreadDetailTemplate(ModelDetailTemplate):
    template = "breads/bread_detail_template.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = []


class BreadDetailPage(DetailPageMixin):
    template = "breads/bread_detail_page.html"
    parent_page_types = ["breads.BreadGeneratedPagesIndexPage"]
    subpage_types = []


class BreadSuggestion(models.Model):
    """A bread suggestion submitted through the demo form page."""

    title = models.CharField("Title", max_length=255)
    description = models.TextField("Description", blank=True)
    tags = TaggableManager("Tags", blank=True)
    is_approved = models.BooleanField(
        "Approved",
        default=False,
        help_text="Approved suggestions have been reviewed by an editor.",
    )
    bread = models.ForeignKey(
        "breads.Bread",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Bread",
        help_text="The bread created from this suggestion once approved.",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "bread suggestion"
        verbose_name_plural = "bread suggestions"

    def __str__(self):
        return self.title


class BreadSuggestionFormField(DaisieFormField):
    page = ParentalKey(
        "breads.BreadSuggestionFormPage",
        related_name="form_fields",
        on_delete=models.CASCADE,
    )


class BreadSuggestionFormPage(DaisieFormPage):
    """Demonstrates a FormPage that creates a model instance, pending approval.

    The model to create and the approval behaviour are set on the page instance
    (see ``load_initial_data``); do not shadow the inherited fields with class
    attributes.
    """

    parent_page_types = ["breads.SuggestBreadPage"]
    subpage_types = []


class BasketPage(StyledPageMixin):
    """Shows the session basket with its total and empty/clear actions."""

    template = "breads/basket_page.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = []
    max_count = 1


class CalendarPage(StyledPageMixin):
    """A Cally calendar of the days breads were added."""

    template = "breads/calendar_page.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = []
    max_count = 1


class SuggestBreadPage(StyledPageMixin):
    """Landing page that points visitors at the bread suggestion form."""

    template = "breads/suggest_bread_page.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = ["breads.BreadSuggestionFormPage"]
    max_count = 1
