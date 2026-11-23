from base.detail_page_mixins import DetailIndexPageMixin, DetailPageMixin
from django.conf import settings
from django.contrib.contenttypes.fields import GenericRelation
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext as _
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import FieldPanel, InlinePanel, MultiFieldPanel
from wagtail.fields import StreamField
from wagtail.models import Orderable
from wagtail.search import index

from wagtail_daisIE.blocks.content import ContentBlock
from wagtail_daisIE.detail_pages.models import (
    GeneratedPagesIndexPage,
    ModelDetailTemplate,
)
from wagtail_daisIE.pages import StyledPageMixin

from .choices import DAY_CHOICES


LAT_LONG_VALIDATOR = RegexValidator(
    regex=r"^(\-?\d+(\.\d+)?),\s*(\-?\d+(\.\d+)?)$",
    message="Lat Long must be a comma-separated numeric lat and long",
    code="invalid_lat_long",
)


class LocationOperatingDay(Orderable, ClusterableModel):
    """
    A day of the week on which a Location has operating hours. Each day holds
    its own time slots (e.g. to allow for a lunch break), which are edited
    with an InlinePanel nested inside the LocationPage's InlinePanel. To be
    used as the parent of a nested InlinePanel, the model must be a
    ClusterableModel.

    This model uses a custom primary key field name (rather than Django's
    default `id`) to demonstrate that InlinePanel works with it.
    """

    custom_id = models.AutoField(primary_key=True)
    location = ParentalKey(
        "locations.Location",
        related_name="operating_days",
        related_query_name="operating_day",
        on_delete=models.CASCADE,
    )
    day = models.CharField(max_length=3, choices=DAY_CHOICES, default="MON")
    closed = models.BooleanField(
        "Closed?",
        default=False,
        blank=True,
        help_text="Tick if location is closed on this day",
    )

    panels = [
        FieldPanel("day"),
        FieldPanel("closed"),
        InlinePanel("time_slots", heading="Opening hours", label="Time slot"),
    ]

    class Meta(Orderable.Meta):
        verbose_name = "operating day"

    def __str__(self):
        if self.closed:
            hours = "Closed"
        else:
            hours = ", ".join(str(slot) for slot in self.time_slots.all()) or "--"
        return f"{self.day}: {hours} {settings.TIME_ZONE}"


class LocationOperatingTimeSlot(Orderable):
    """
    An opening and closing time within a LocationOperatingDay.
    """

    custom_id = models.AutoField(primary_key=True)
    day = ParentalKey(
        "LocationOperatingDay", related_name="time_slots", on_delete=models.CASCADE
    )
    opening_time = models.TimeField()
    closing_time = models.TimeField()

    panels = [
        FieldPanel("opening_time"),
        FieldPanel("closing_time"),
    ]

    class Meta(Orderable.Meta):
        verbose_name = "time slot"

    def __str__(self):
        opening = self.opening_time.strftime("%H:%M")
        closing = self.closing_time.strftime("%H:%M")
        return f"{opening} - {closing}"

    def clean(self):
        super().clean()
        if (
            self.opening_time
            and self.closing_time
            and self.opening_time >= self.closing_time
        ):
            raise ValidationError(
                {"closing_time": "Closing time must be after opening time."}
            )


class Location(ClusterableModel):
    """A bakery branch."""

    name = models.CharField(max_length=255)
    introduction = models.TextField(help_text="Text to describe the page", blank=True)
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    body = StreamField(ContentBlock(), blank=True, use_json_field=True)
    address = models.TextField()
    lat_long = models.CharField(max_length=36, validators=[LAT_LONG_VALIDATOR])
    detail_pages = GenericRelation(
        "locations.LocationDetailPage",
        content_type_field="source_content_type",
        object_id_field="source_object_id",
        related_query_name="location_detail_pages",
    )

    search_fields = [
        index.SearchField("name"),
        index.SearchField("address"),
        index.SearchField("body"),
    ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        page = self.detail_pages.filter(live=True).first()
        return page.get_url() if page is not None else f"/locations/#location-{self.pk}"

    @property
    def lat(self):
        return self.lat_long.split(",")[0]

    @property
    def long(self):
        return self.lat_long.split(",")[1]

    # Determines if the location is currently open.
    # This iterates over the related objects in Python rather than querying
    # the database, so that it also works with unsaved data in previews.
    def is_open(self):
        now = timezone.localtime()
        current_time = now.time()
        current_day = now.strftime("%a").upper()
        for operating_day in self.operating_days.all():
            if operating_day.day != current_day or operating_day.closed:
                continue
            for slot in operating_day.time_slots.all():
                if slot.opening_time <= current_time <= slot.closing_time:
                    return True
        return False


class LocationsIndexPage(DetailIndexPageMixin):
    """
    A Page model that creates an index page (a listview)
    """

    template = "locations/locations_index_page.html"
    introduction = models.TextField(help_text="Text to describe the page", blank=True)
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Landscape mode only; horizontal width between 1000px and 3000px.",
    )

    template = "locations/locations_index_page.html"
    subpage_types = ["locations.LocationGeneratedPagesIndexPage"]
    parent_page_types = ["base.HomePage"]
    max_count = 1

    content_panels = StyledPageMixin.content_panels + [
        MultiFieldPanel(
            [FieldPanel("introduction"), FieldPanel("image")],
            heading=_("Promo"),
            classname="collapsed",
        ),
    ]


class LocationGeneratedPagesIndexPage(GeneratedPagesIndexPage):
    parent_page_types = ["locations.LocationsIndexPage"]
    subpage_types = ["locations.LocationDetailPage"]


class LocationDetailTemplate(ModelDetailTemplate):
    template = "locations/location_detail_template.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = []


class LocationDetailPage(DetailPageMixin):
    template = "locations/location_detail_page.html"
    parent_page_types = ["locations.LocationGeneratedPagesIndexPage"]
    subpage_types = []
