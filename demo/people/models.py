from base.detail_page_mixins import DetailIndexPageMixin, DetailPageMixin
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import FieldPanel
from wagtail.fields import StreamField
from wagtail.models import Orderable
from wagtail.search import index

from wagtail_daisIE.blocks.content import ContentBlock
from wagtail_daisIE.detail_pages.models import (
    GeneratedPagesIndexPage,
    ModelDetailTemplate,
)


class SocialLink(Orderable):
    """A social profile edited inline on its ``Person``."""

    PLATFORM_CHOICES = [
        ("github", "GitHub"),
        ("twitter", "Twitter/X"),
        ("linkedin", "LinkedIn"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
        ("mastodon", "Mastodon"),
        ("website", "Personal Website"),
    ]

    person = ParentalKey(
        "people.Person", related_name="social_links", on_delete=models.CASCADE
    )
    platform = models.CharField(max_length=32, choices=PLATFORM_CHOICES)
    url = models.URLField()

    panels = [FieldPanel("platform"), FieldPanel("url")]

    class Meta(Orderable.Meta):
        verbose_name = "social link"
        verbose_name_plural = "social links"

    def __str__(self):
        return f"{self.get_platform_display()}: {self.url}"


class Person(index.Indexed, ClusterableModel):
    """Bakery staff; ``base.Author`` is the editorial author snippet."""

    name = models.CharField(max_length=255)
    introduction = models.TextField(blank=True)
    job_title = models.CharField(max_length=255, blank=True)
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    location = models.ForeignKey(
        "locations.Location",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    body = StreamField(ContentBlock(), blank=True, use_json_field=True)
    detail_pages = GenericRelation(
        "people.PersonDetailPage",
        content_type_field="source_content_type",
        object_id_field="source_object_id",
        related_query_name="person_detail_pages",
    )

    search_fields = [
        index.SearchField("name"),
        index.SearchField("introduction"),
        index.SearchField("body"),
    ]

    class Meta:
        ordering = ["name"]
        verbose_name = "person"
        verbose_name_plural = "people"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        page = self.detail_pages.filter(live=True).first()
        return page.get_url() if page is not None else f"/people/#person-{self.pk}"


class PeopleIndexPage(DetailIndexPageMixin):
    template = "people/people_index_page.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = ["people.PersonGeneratedPagesIndexPage"]
    max_count = 1


class PersonGeneratedPagesIndexPage(GeneratedPagesIndexPage):
    parent_page_types = ["people.PeopleIndexPage"]
    subpage_types = ["people.PersonDetailPage"]


class PersonDetailTemplate(ModelDetailTemplate):
    template = "people/person_detail_template.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = []


class PersonDetailPage(DetailPageMixin):
    template = "people/person_detail_page.html"
    parent_page_types = ["people.PersonGeneratedPagesIndexPage"]
    subpage_types = []
