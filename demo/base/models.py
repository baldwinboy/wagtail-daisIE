from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.utils.translation import gettext as _
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import (
    FieldPanel,
    HelpPanel,
    MultiFieldPanel,
)
from wagtail.contrib.settings.models import (
    BaseGenericSetting,
    BaseSiteSetting,
    register_setting,
)
from wagtail.fields import RichTextField
from wagtail.models import (
    Collection,
    DraftStateMixin,
    LockableMixin,
    PreviewableMixin,
    RevisionMixin,
    TranslatableMixin,
    WorkflowMixin,
)
from wagtail.search import index

from base.detail_page_mixins import DetailIndexPageMixin, DetailPageMixin
from wagtail_daisIE.detail_pages.models import (
    GeneratedPagesIndexPage,
    ModelDetailTemplate,
)
from wagtail_daisIE.forms.fields import DaisieFormField
from wagtail_daisIE.forms.models import DaisieFormPage
from wagtail_daisIE.pages import StyledPageMixin


class Author(
    WorkflowMixin,
    DraftStateMixin,
    LockableMixin,
    RevisionMixin,
    PreviewableMixin,
    index.Indexed,
    ClusterableModel,
):
    """An editorial author, linked from blog posts and recipes.

    Registered through ``AuthorViewSet`` in ``wagtail_hooks.py``.
    """

    first_name = models.CharField("First name", max_length=254)
    last_name = models.CharField("Last name", max_length=254)
    job_title = models.CharField("Job title", max_length=254)

    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    workflow_states = GenericRelation(
        "wagtailcore.WorkflowState",
        content_type_field="base_content_type",
        object_id_field="object_id",
        related_query_name="author",
        for_concrete_model=False,
    )

    revisions = GenericRelation(
        "wagtailcore.Revision",
        content_type_field="base_content_type",
        object_id_field="object_id",
        related_query_name="author",
        for_concrete_model=False,
    )

    search_fields = [
        index.SearchField("first_name"),
        index.SearchField("last_name"),
        index.FilterField("job_title"),
        index.SearchField("job_title"),
        index.AutocompleteField("first_name"),
        index.AutocompleteField("last_name"),
    ]

    @property
    def thumb_image(self):
        return self.image.get_rendition("fill-50x50").img_tag() if self.image else ""

    @property
    def preview_modes(self):
        return PreviewableMixin.DEFAULT_PREVIEW_MODES + [("blog_post", _("Blog post"))]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def get_preview_template(self, request, mode_name):
        from blog.models import BlogPage

        if mode_name == "blog_post":
            return BlogPage.template
        return "blog/preview/person.html"

    def get_preview_context(self, request, mode_name):
        from blog.models import BlogPage

        context = super().get_preview_context(request, mode_name)
        if mode_name == self.default_preview_mode:
            return context

        page = BlogPage.objects.filter(blog_person_relationship__person=self).first()
        if page:
            page.authors = [
                self if author.pk == self.pk else author for author in page.authors()
            ]
            if not self.live:
                page.authors.append(self)
        else:
            page = BlogPage.objects.first()
            if page is not None:
                page.authors = [self]

        if page is not None:
            context["page"] = page
        return context

    class Meta:
        verbose_name = "author"
        verbose_name_plural = "authors"


class FooterText(
    DraftStateMixin,
    RevisionMixin,
    PreviewableMixin,
    TranslatableMixin,
    models.Model,
):
    """Editable site footer text, rendered by ``navigation_tags``."""

    body = RichTextField()

    revisions = GenericRelation(
        "wagtailcore.Revision",
        content_type_field="base_content_type",
        object_id_field="object_id",
        related_query_name="footer_text",
        for_concrete_model=False,
    )

    class Meta(TranslatableMixin.Meta):
        verbose_name = "footer text"
        verbose_name_plural = "footer text"

    def __str__(self):
        return "Footer text"

    def get_preview_template(self, request, mode_name):
        return "base.html"

    def get_preview_context(self, request, mode_name):
        return {"footer_text": self.body}


class StandardPage(StyledPageMixin):
    template = "styled_page.html"
    """A generic content page (used for About)."""

    introduction = models.TextField(help_text="Text to describe the page", blank=True)
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Landscape mode only; horizontal width between 1000px and 3000px.",
    )
    content_panels = StyledPageMixin.content_panels + [
        MultiFieldPanel(
            [FieldPanel("introduction"), FieldPanel("image")],
            heading=_("Promo"),
            classname="collapsed",
        ),
    ]


class HomePage(StyledPageMixin):
    template = "styled_page.html"
    """The site homepage: hero, promo and featured sections."""

    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Homepage image",
    )
    hero_text = models.CharField(
        max_length=255, help_text="Write an introduction for the bakery"
    )
    hero_cta = models.CharField(
        verbose_name="Hero CTA",
        max_length=255,
        help_text="Text to display on Call to Action",
    )
    hero_cta_link = models.ForeignKey(
        "wagtailcore.Page",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        verbose_name="Hero CTA link",
        help_text="Choose a page to link to for the Call to Action",
    )

    lead_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Promo image",
    )
    lead_title = models.CharField(
        blank=True, max_length=255, help_text="Title to display above the promo copy"
    )
    lead_text = RichTextField(
        null=True, blank=True, max_length=1000, help_text="Write some promotional copy"
    )

    featured_section_1_title = models.CharField(
        blank=True,
        max_length=255,
        help_text="Heading for the first featured section",
    )
    featured_section_1 = models.ForeignKey(
        "wagtailcore.Page",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="First featured section for the homepage.",
        verbose_name="Featured section 1",
    )
    featured_section_2_title = models.CharField(
        blank=True,
        max_length=255,
        help_text="Heading for the second featured section",
    )
    featured_section_2 = models.ForeignKey(
        "wagtailcore.Page",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Second featured section for the homepage.",
        verbose_name="Featured section 2",
    )
    featured_section_3_title = models.CharField(
        blank=True,
        max_length=255,
        help_text="Heading for the third featured section",
    )
    featured_section_3 = models.ForeignKey(
        "wagtailcore.Page",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Third featured section for the homepage.",
        verbose_name="Featured section 3",
    )

    content_panels = StyledPageMixin.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("image"),
                FieldPanel("hero_text", required_on_save=True),
                MultiFieldPanel(
                    [
                        FieldPanel("hero_cta"),
                        FieldPanel("hero_cta_link"),
                    ]
                ),
            ],
            heading="Hero section",
        ),
        HelpPanel(
            "Use the sections below to configure "
            "the homepage hero, promo, and featured sections."
        ),
        MultiFieldPanel(
            [
                FieldPanel("lead_image"),
                FieldPanel("lead_title"),
                FieldPanel("lead_text"),
            ],
            heading="Promo section",
        ),
        MultiFieldPanel(
            [
                MultiFieldPanel(
                    [
                        FieldPanel("featured_section_1_title"),
                        FieldPanel("featured_section_1"),
                    ]
                ),
                MultiFieldPanel(
                    [
                        FieldPanel("featured_section_2_title"),
                        FieldPanel("featured_section_2"),
                    ]
                ),
                MultiFieldPanel(
                    [
                        FieldPanel("featured_section_3_title"),
                        FieldPanel("featured_section_3"),
                    ]
                ),
            ],
            heading="Featured homepage sections",
        ),
    ]

    subpage_types = [
        "base.StandardPage",
        "base.GalleryPage",
        "base.ContactFormPage",
        "base.AuthorsIndexPage",
        "blog.BlogIndexPage",
        "breads.BreadsIndexPage",
        "breads.BreadSuggestionFormPage",
        "breads.BasketPage",
        "breads.CalendarPage",
        "breads.SuggestBreadPage",
        "locations.LocationsIndexPage",
        "recipes.RecipesIndexPage",
        "people.PeopleIndexPage",
    ]

    def __str__(self):
        return self.title


class GalleryPage(StandardPage):
    template = "styled_page.html"
    """Lists every image in a chosen collection."""

    collection = models.ForeignKey(
        Collection,
        limit_choices_to=~models.Q(name__in=["Root"]),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        help_text="Select the image collection for this gallery.",
    )

    content_panels = StandardPage.content_panels + [
        FieldPanel("collection"),
    ]

    subpage_types = []


class ContactFormField(DaisieFormField):
    page = ParentalKey(
        "base.ContactFormPage", related_name="form_fields", on_delete=models.CASCADE
    )


class ContactFormPage(DaisieFormPage):
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    content_panels = [
        *DaisieFormPage.content_panels,
        FieldPanel("image"),
    ]


@register_setting(icon="cog")
class GenericSettings(ClusterableModel, PreviewableMixin, BaseGenericSetting):
    mastodon_url = models.URLField(verbose_name="Mastodon URL", blank=True)
    github_url = models.URLField(verbose_name="GitHub URL", blank=True)
    organisation_url = models.URLField(verbose_name="Organisation URL", blank=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("github_url"),
                FieldPanel("mastodon_url"),
                FieldPanel("organisation_url"),
            ],
            "Social settings",
        )
    ]

    def get_preview_template(self, request, mode_name):
        return "base.html"


@register_setting(icon="site")
class SiteSettings(BaseSiteSetting):
    title_suffix = models.CharField(
        verbose_name="Title suffix",
        max_length=255,
        help_text="The suffix for the title meta tag e.g. ' | The Wagtail Bakery'",
        default="The Wagtail Bakery",
    )

    panels = [
        FieldPanel("title_suffix"),
    ]


class AuthorsIndexPage(DetailIndexPageMixin):
    """Navigable authors listing; holds the authors Feed block."""

    parent_page_types = ["base.HomePage"]
    subpage_types = ["base.AuthorGeneratedPagesIndexPage"]


class AuthorGeneratedPagesIndexPage(GeneratedPagesIndexPage):
    parent_page_types = ["base.AuthorsIndexPage"]
    subpage_types = ["base.AuthorDetailPage"]


class AuthorDetailTemplate(ModelDetailTemplate):
    template = "base/author_detail_template.html"
    parent_page_types = ["base.HomePage"]
    subpage_types = []


class AuthorDetailPage(DetailPageMixin):
    parent_page_types = ["base.AuthorGeneratedPagesIndexPage"]
    subpage_types = []
