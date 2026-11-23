"""Shared detail-page wiring for the demo's snippet-backed content types."""

from wagtail_daisIE.detail_pages.models import (
    GeneratedPagesRouteMixin,
    ModelDetailPage,
)
from wagtail_daisIE.pages import StyledPageMixin


class DetailIndexPageMixin(GeneratedPagesRouteMixin, StyledPageMixin):
    """A navigable listing page that routes into its generated index."""

    template = None
    max_count = 1

    class Meta:
        abstract = True


class DetailPageMixin(ModelDetailPage):
    """A generated page whose slug/title come from ``source.name``."""

    template = None

    class Meta:
        abstract = True
