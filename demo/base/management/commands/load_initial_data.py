"""Load bakerydemo-equivalent content from ``demo/fixtures``.

Content (pages, posts, people, images) is read from
``demo/fixtures/content.json``; media is read from
``demo/fixtures/media/original_images``. DaisyUI themes, menus, error pages and
other configured snippets are seeded programmatically because themes and menus
use revisions and orderable models that are a poor fit for flat fixtures.
"""

from __future__ import annotations

import json
import logging
import re

from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

import wagtail

from blog.models import BlogIndexPage, BlogPage
from breads.models import (
    BasketPage,
    Bread,
    BreadDetailTemplate,
    BreadGeneratedPagesIndexPage,
    BreadIngredient,
    BreadsIndexPage,
    BreadSuggestionFormPage,
    BreadType,
    CalendarPage,
    Country,
    SuggestBreadPage,
)
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractUser
from django.core.files.base import ContentFile
from django.core.files.images import get_image_dimensions
from django.core.management.base import BaseCommand, CommandError
from django.utils.dateparse import parse_datetime
from locations.models import (
    Location,
    LocationDetailTemplate,
    LocationGeneratedPagesIndexPage,
    LocationsIndexPage,
)
from people.models import (
    PeopleIndexPage,
    Person,
    PersonDetailTemplate,
    PersonGeneratedPagesIndexPage,
)
from recipes.models import (
    Recipe,
    RecipeDetailTemplate,
    RecipeGeneratedPagesIndexPage,
    RecipesIndexPage,
)
from wagtail.images.models import Image
from wagtail.models import Collection
from wagtail.rich_text import RichText
from wagtail.users.models import UserProfile

from base.models import (
    Author,
    AuthorsIndexPage,
    ContactFormField,
    ContactFormPage,
    FooterText,
    GalleryPage,
    GenericSettings,
    HomePage,
    SiteSettings,
    StandardPage,
)
from wagtail_daisIE.allauth_emails.models import AllauthEmailOverride
from wagtail_daisIE.assets.models import DaisyUIFavicon
from wagtail_daisIE.errors.models import ErrorPage
from wagtail_daisIE.feeds.models import Feed
from wagtail_daisIE.menus.models import DaisyUIMenu
from wagtail_daisIE.models import (
    DaisyUITheme,
    DaisyUIThemeBackground,
    DaisyUIThemeColors,
    DaisyUIThemeEffects,
    DaisyUIThemeFontCDN,
    DaisyUIThemeFontFamily,
    DaisyUIThemeFonts,
    DaisyUIThemeRadii,
    DaisyUIThemeSizes,
)
from wagtail_daisIE.notifications.models import (
    Audience,
    AudienceMember,
    EmailTemplate,
)


logger = logging.getLogger(__name__)

FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent.parent / "fixtures"
CONTENT_FILE = FIXTURES_DIR / "content.json"
IMAGES_DIR = FIXTURES_DIR / "media" / "original_images"

# Dark mode palette shipped with the demo. Values are 6-digit hex and are
# normalised to the alpha-aware ``#rrggbbff`` format used by the theme fields.
DARK_MODE_DEFAULT_COLORS: dict[str, str] = {
    "base_100": "#0F0A1A",
    "base_200": "#1A0A1F",
    "base_300": "#4a1942",
    "base_content": "#FDF2F8",
    "primary": "#0F0A1A",
    "primary_content": "#FDF2F8",
    "secondary": "#1A0A1F",
    "secondary_content": "#FBCFE8",
    "accent": "#7c3aed",
    "accent_content": "#e84a7a",
    "neutral": "#4a1942",
    "neutral_content": "#e84a7a",
    "info": "#fbcfe8",
    "info_content": "#e84a7a",
    "success": "#d1fae5",
    "success_content": "#10b981",
    "warning": "#fef3c7",
    "warning_content": "#f59e0b",
    "error": "#fee2e2",
    "error_content": "#ef4444",
}

GOOGLE_FONT_CDN = "https://fonts.googleapis.com/css2?family=Marcellus&family=Inter:wght@400;600;700&display=swap"

# Palette approximating the Wagtail Bakery demo (:root variables).
BAKERY_COLORS: dict[str, str] = {
    "primary": "#c55302",
    "primary_content": "#ffffff",
    "secondary": "#87744f",
    "secondary_content": "#ffffff",
    "accent": "#825600",
    "accent_content": "#f5f3e9",
    "neutral": "#333333",
    "neutral_content": "#f5f3e9",
    "base_100": "#ffffff",
    "base_200": "#f5f3e9",
    "base_300": "#e1dcd3",
    "base_content": "#333333",
    "info": "#00bafe",
    "info_content": "#042e49",
    "success": "#00d390",
    "success_content": "#004c39",
    "warning": "#fcb700",
    "warning_content": "#793205",
    "error": "#ff637d",
    "error_content": "#4d0218",
}


def _hexa(value: str) -> str:
    """Normalise a hex colour to the 8-digit ``#rrggbbff`` form."""
    value = value.strip()
    if len(value) == 7:
        return f"{value}ff"
    return value


def _load_content() -> dict[str, Any]:
    if not CONTENT_FILE.is_file():
        raise CommandError(f"Missing fixture file: {CONTENT_FILE}")
    return json.loads(CONTENT_FILE.read_text(encoding="utf-8"))


def _dimensions_from_path(path: Path) -> tuple[int, int]:
    with path.open("rb") as fh:
        w, h = get_image_dimensions(fh)
    if w and h:
        return w, h
    if path.suffix.lower() == ".svg":
        text = path.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'viewBox="0\s+0\s+([\d.]+)\s+([\d.]+)"', text)
        if m:
            return int(float(m.group(1))), int(float(m.group(2)))
    raise CommandError(f"Could not read dimensions for {path}")


def _wagtail_image_from_spec(
    spec: dict[str, Any],
    *,
    collection_names: dict[int, str],
    cache: dict[str, Image],
    users_by_username: dict[str, AbstractUser],
    default_user: AbstractUser,
) -> Image:
    """Create a Wagtail image from an inlined fixture spec."""
    cache_key = spec["file"]
    if cache_key in cache:
        return cache[cache_key]

    path = IMAGES_DIR / Path(spec["file"]).name
    if not path.is_file():
        raise CommandError(f"Missing image file: {path}")

    width, height = _dimensions_from_path(path)
    file_size = path.stat().st_size
    with path.open("rb") as fh:
        data = fh.read()
    django_file = ContentFile(data, name=path.name)

    collection_name = collection_names.get(spec.get("collection"), "Root")
    root = Collection.get_first_root_node()
    collection = root.get_children().filter(name=collection_name).first()
    if collection is None:
        collection = root.add_child(name=collection_name)

    uploader = default_user
    for username in spec.get("uploaded_by_user") or []:
        if username in users_by_username:
            uploader = users_by_username[username]
            break

    img = Image(
        title=spec["title"],
        description=spec.get("description", ""),
        collection=collection,
        width=width,
        height=height,
        file_size=file_size,
        uploaded_by_user=uploader,
    )
    for key in (
        "focal_point_x",
        "focal_point_y",
        "focal_point_width",
        "focal_point_height",
    ):
        if spec.get(key) is not None:
            setattr(img, key, spec[key])

    img.file.save(path.name, django_file, save=False)
    img.save()

    Image.objects.filter(pk=img.pk).update(
        created_at=parse_datetime(spec["created_at"])
    )

    cache[cache_key] = img
    return img


def _blocks_to_stream(
    blocks: list[dict[str, Any]],
    *,
    load_image: Callable[[str], Image],
) -> list[tuple[str, Any]]:
    out: list[tuple[str, Any]] = []
    for block in blocks:
        btype = block["type"]
        value = block["value"]
        if btype in ("paragraph_block", "rich_text"):
            out.append(("rich_text", {"text": RichText(value)}))
        elif btype == "heading_block":
            sizes = {"h2": "text-5xl", "h3": "text-4xl", "h4": "text-2xl"}
            out.append(
                (
                    "header",
                    {
                        "text": value.get("heading_text", ""),
                        "design": {
                            "typography": {
                                "font_size": sizes.get(value.get("size"), "text-4xl"),
                                "font_weight": "font-normal",
                            }
                        },
                        "audience": {},
                    },
                )
            )
        elif btype == "image_block":
            out.append(
                (
                    "image",
                    {
                        "image": load_image(value["image"]),
                        "caption": value.get("caption", ""),
                        "attribution": value.get("attribution", ""),
                    },
                )
            )
        elif btype == "block_quote":
            out.append(
                (
                    "blockquote",
                    {
                        "text": value.get("text", ""),
                        "attribute_name": value.get("attribute_name", ""),
                    },
                )
            )
        elif btype == "embed_block":
            url = value if isinstance(value, str) else value.get("url", "")
            out.append(
                (
                    "embed",
                    {
                        "url": url,
                        "design": {
                            "size": {
                                "aspect": "video",
                                "width": {"width": "w-full"},
                            }
                        },
                    },
                )
            )
        elif btype == "ingredients_list":
            items = "".join(f"<li>{item}</li>" for item in value or [])
            out.append(("rich_text", {"text": RichText(f"<ul>{items}</ul>")}))
        elif btype == "steps_list":
            items = "".join(
                "<li>{text} <em>({difficulty})</em></li>".format(
                    text=step.get("text", ""),
                    difficulty=step.get("difficulty", ""),
                )
                for step in value or []
            )
            out.append(("rich_text", {"text": RichText(f"<ol>{items}</ol>")}))
        elif btype == "table_block":
            out.append(("rich_text", {"text": RichText(_table_html(value))}))
        elif btype == "typed_table_block":
            out.append(("rich_text", {"text": RichText(_typed_table_html(value))}))
        else:
            logger.warning("Skipping unsupported demo block type %r", btype)
    return out


def _table_html(value):
    """Render a bakerydemo ``table_block`` value as an HTML table."""
    rows = (value or {}).get("data") or []
    header = bool((value or {}).get("first_row_is_table_header"))
    html = ["<table>"]
    for index, row in enumerate(rows):
        cells = "".join(f"<td>{cell}</td>" for cell in row)
        if header and index == 0:
            cells = cells.replace("<td>", "<th>").replace("</td>", "</th>")
        html.append(f"<tr>{cells}</tr>")
    html.append("</table>")
    return "".join(html)


def _typed_table_html(value):
    """Render a bakerydemo ``typed_table_block`` value as an HTML table."""
    value = value or {}
    headings = [column.get("heading", "") for column in value.get("columns") or []]
    html = ["<table>"]
    if headings:
        html.append(
            "<tr>" + "".join(f"<th>{heading}</th>" for heading in headings) + "</tr>"
        )
    for row in value.get("rows") or []:
        cells = "".join(f"<td>{cell}</td>" for cell in row.get("values") or [])
        html.append(f"<tr>{cells}</tr>")
    html.append("</table>")
    return "".join(html)


def _section_design(color: str) -> dict:
    return {
        "background": [
            {
                "type": "layer",
                "value": {
                    "layer_type": "color",
                    "color": color,
                },
            }
        ],
        "padding": {
            "top": "pt-8",
            "bottom": "pb-8",
        },
    }


def _ensure_theme(
    name: str,
    *,
    default: bool = False,
    prefers_dark: bool = False,
    colors: dict[str, str] | None = None,
    with_fonts: bool = True,
    force: bool = False,
) -> DaisyUITheme:
    """Create (or refresh) a DaisyUI theme with all of its related options."""
    if force:
        DaisyUITheme.objects.filter(name=name).delete()

    theme, created = DaisyUITheme.objects.get_or_create(
        name=name,
        defaults={
            "default": default,
            "prefers_dark": prefers_dark,
            "color_scheme": "dark" if prefers_dark else "light",
        },
    )
    if created or force or not theme.colors.exists():
        DaisyUIThemeColors.objects.create(
            theme=theme, **{k: _hexa(v) for k, v in (colors or {}).items()}
        )
    if created or force or not theme.radii.exists():
        DaisyUIThemeRadii.objects.create(theme=theme)
    if created or force or not theme.sizes.exists():
        DaisyUIThemeSizes.objects.create(theme=theme)
    if created or force or not theme.effects.exists():
        DaisyUIThemeEffects.objects.create(theme=theme)
    if created or force or not theme.background.exists():
        DaisyUIThemeBackground.objects.create(theme=theme)

    if created or force or not theme.main_design:
        theme.main_design = _as_stream_data(
            [
                {
                    "type": "main",
                    "value": {
                        "layout": "",
                        "size": {
                            "width": {"width": "w-full", "max_width": "max-w-6xl"}
                        },
                        "margin": {"left": "ml-auto", "right": "mr-auto"},
                        "padding": {
                            "right": "pr-4",
                            "left": "pl-4",
                        },
                    },
                }
            ]
        )
        theme.save()

    if with_fonts and (created or force or not theme.fonts.exists()):
        fonts = DaisyUIThemeFonts.objects.create(theme=theme)
        DaisyUIThemeFontFamily.objects.create(
            fonts=fonts,
            role="heading",
            font_family="Marcellus",
            generic_font_family="serif",
        )
        DaisyUIThemeFontFamily.objects.create(
            fonts=fonts,
            role="body",
            font_family="Inter",
            generic_font_family="sans-serif",
        )
        DaisyUIThemeFontCDN.objects.create(
            theme=theme, url=GOOGLE_FONT_CDN, label="Google Fonts"
        )
    return theme


def _as_stream_data(value):
    """Recursively convert ``{"type", "value"}`` dicts to ``(type, value)`` tuples.

    Wagtail's ``StreamBlock.to_python`` normalises the tuple form at every
    nesting level, but the dict form is left as raw data for nested streams,
    so chooser instances (pages, snippets) survive un-prepared and fail JSON
    serialisation on save. Tuples must be recursed into as well, since some
    callers (e.g. the navbar ``branding`` argument) hand us tuple form with
    raw dicts nested inside.
    """
    if isinstance(value, dict):
        if "type" in value and "value" in value:
            return (value["type"], _as_stream_data(value["value"]))
        return {key: _as_stream_data(val) for key, val in value.items()}
    if isinstance(value, list):
        return [_as_stream_data(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_as_stream_data(item) for item in value)
    return value


#: Navigation entries in bakerydemo order: (label, slug).
NAV_SECTIONS = [
    ("Breads", "breads"),
    ("Locations", "locations"),
    ("Blog", "blog"),
    ("Recipes", "recipes"),
    ("Gallery", "gallery"),
    ("Contact Us", "contact-us"),
    ("About", "about"),
]


def _nav_body(home):
    """Build the main-navigation body: section links plus the search box."""
    body = []
    for label, slug in NAV_SECTIONS:
        page = home.get_children().filter(slug=slug).first()
        if page is None:
            continue
        body.append(
            {
                "type": "link",
                "value": {
                    "text": label,
                    "destination": [{"type": "link_page", "value": page}],
                    "open_in_new_tab": False,
                },
            }
        )
    basket_page = home.get_children().filter(slug="basket").first()
    if basket_page is not None:
        body.append(
            {
                "type": "link",
                "value": {
                    "text": "",
                    "icon": "mdi:cart",
                    "label": "Basket",
                    "destination": [{"type": "link_page", "value": basket_page}],
                    "open_in_new_tab": False,
                },
            }
        )
    body.append(
        {
            "type": "search",
            "value": {
                "search_url": "/search/",
                "search_parameter": "q",
                "search_placeholder": "Search",
                "method": "get",
                "input_color": "",
            },
        }
    )
    return body


def _ensure_menu(
    name: str,
    *,
    layout: str,
    body: list[dict[str, Any]],
    force: bool = False,
    **defaults: Any,
) -> DaisyUIMenu:
    """Create (or refresh) a demo menu snippet."""
    menu, created = DaisyUIMenu.objects.get_or_create(
        name=name, defaults={"layout": layout}
    )
    if created or force:
        menu.layout = layout
        for field, field_value in defaults.items():
            setattr(menu, field, _as_stream_data(field_value))
        menu.body = _as_stream_data(body)
        menu.save()
    return menu


def _ensure_newsletter_audience():
    audience, _ = Audience.objects.get_or_create(
        name="Newsletter",
        defaults={"description": "People who signed up for the demo newsletter."},
    )
    for email, name in (
        ("roberta@example.com", "Roberta"),
        ("olivia@example.com", "Olivia"),
    ):
        AudienceMember.objects.get_or_create(
            audience=audience, email=email, defaults={"name": name}
        )
    return audience


def _ensure_email_template(theme, name, subject, paragraphs, *, force=False):
    template = EmailTemplate.objects.filter(name=name).first()
    if template and not force:
        return template
    template, _ = EmailTemplate.objects.update_or_create(
        name=name,
        defaults={"subject": subject, "email_theme": theme},
    )
    template.content = [
        {
            "type": "section",
            "value": {
                "design": {},
                "content": [
                    {
                        "type": "rich_text",
                        "value": {"text": paragraphs, "design": {}, "audience": {}},
                    }
                ],
            },
        }
    ]
    template.save()
    return template


def _ensure_allauth_overrides(confirm, reset):
    for prefix in (
        "account/email/email_confirmation_signup",
        "account/email/email_confirmation",
    ):
        AllauthEmailOverride.objects.update_or_create(
            template_prefix=prefix,
            defaults={"email_template": confirm, "is_active": True},
        )
    AllauthEmailOverride.objects.update_or_create(
        template_prefix="account/email/password_reset_key",
        defaults={"email_template": reset, "is_active": True},
    )


def _ensure_error_pages():
    specs = {
        403: (
            "Access denied",
            "<p>You do not have permission to view this page.</p>",
        ),
        404: (
            "Page not found",
            "<p>We could not find the page you were looking for.</p>",
        ),
        500: (
            "Something went wrong",
            "<p>An unexpected error occurred. Please try again later.</p>",
        ),
    }
    for code, (title, text) in specs.items():
        page, _ = ErrorPage.objects.update_or_create(
            status_code=code, defaults={"title": title, "is_active": True}
        )
        page.body = _as_stream_data([{"type": "rich_text", "value": {"text": text}}])
        page.save()


def _ensure_contact_fields(contact_page, *, force=False):
    fields = [
        ("name", "Your name", "singleline", True),
        ("email", "Your email", "email", True),
        ("message", "Your message", "multiline", True),
    ]

    for sort_order, (clean_name, label, field_type, required) in enumerate(
        fields,
        start=1,
    ):
        field, created = ContactFormField.objects.get_or_create(
            page=contact_page,
            clean_name=clean_name,
            defaults={
                "label": label,
                "field_type": field_type,
                "required": required,
                "sort_order": sort_order,
            },
        )
        if not created and force:
            field.label = label
            field.field_type = field_type
            field.required = required
            field.sort_order = sort_order
            field.save()

    contact_page.save_revision().publish()


def _ensure_section_pages(home, theme, data, load_image, *, force=False):
    """Create the top-level section index pages the home page links to."""
    specs = [
        (AuthorsIndexPage, "Authors", "authors"),
        (LocationsIndexPage, "Locations", "locations"),
        (RecipesIndexPage, "Recipes", "recipes"),
        (PeopleIndexPage, "People", "people"),
    ]
    for page_class, title, slug in specs:
        page = _ensure_page(home, page_class, title, slug, [], theme=theme, force=force)
        if slug == "locations":
            page.introduction = (
                "You can find our fine bakeries in friendly cities all over the world."
            )
            page.save_revision().publish()
        elif slug == "recipes":
            page.introduction = (
                "These recipes are sure to impress your friends and family."
            )
            page.save_revision().publish()

    about = data.get("about") or {}
    about_image = _safe_image(load_image, about.get("image")) or _safe_image(
        load_image, "misc-breads"
    )
    about_body = [
        (
            "hero",
            {
                "overlay": True,
                "full_width": True,
                "content": [
                    _home_heading(
                        about.get("title", "About"),
                        "text-6xl",
                        text_color="text-base-100",
                        md="text-8xl",
                    )
                ],
                "design": {
                    "background": [
                        {
                            "type": "layer",
                            "value": {
                                "layer_type": "image",
                                "image": about_image,
                                "position": "center",
                                "size": "cover",
                            },
                        }
                    ],
                    "size": {"height": {"min_height": "min-h-[40rem]"}},
                },
                "alignment": {
                    "content_align": "items-end",
                    "content_justify": "justify-start",
                },
                "audience": {},
            },
        ),
        *_with_column(
            [
                {"type": "rich_text", "value": {"text": about.get("introduction", "")}},
                *_as_block_dicts(_fixture_blocks(about.get("body"), load_image)),
            ]
        ),
    ]
    _ensure_page(
        home,
        StandardPage,
        about.get("title", "About"),
        "about",
        about_body,
        theme=theme,
        force=force,
    )

    gallery = data.get("gallery") or {}
    collection_index = gallery.get("collection", 2)
    collection_name = data.get("collections", {}).get(str(collection_index))
    # Curate to the reference gallery's 11 distinct images (no -2/-3 dupes).
    _REFERENCE_GALLERY_KEYS = [
        "dark-rye-sourdough",
        "artisan-boule",
        "seeded-harvest-loaf",
        "rustic-country-loaf",
        "golden-baguettes",
        "misc-breads",
        "yeast",
        "bedouins",
        "landshvedebr-d",
        "soda-bread",
    ]
    gallery_items = []
    for key in _REFERENCE_GALLERY_KEYS:
        spec = data.get("images", {}).get(key)
        if spec is None or str(spec.get("collection")) != str(collection_index):
            continue
        image = _safe_image(load_image, key)
        if image is None:
            continue
        gallery_items.append(
            (
                "layout_item",
                {
                    "content": [
                        (
                            "image",
                            {
                                "image": image,
                                "image_source": "static",
                                "image_expression": "",
                                "rendition": "fill-300x200-c75",
                                "caption": spec.get("title", ""),
                                "attribution": "",
                                "design": {},
                                "audience": {},
                            },
                        )
                    ],
                    "design": {},
                    "audience": {},
                },
            )
        )
    gallery_blocks = [
        {"type": "rich_text", "value": {"text": gallery.get("introduction", "")}},
        {
            "type": "grid",
            "value": {
                "num_columns": 3,
                "content": gallery_items,
                "design": {},
                "audience": {},
            },
        },
    ]
    gallery_page = _ensure_page(
        home,
        GalleryPage,
        gallery.get("title", "Gallery"),
        "gallery",
        _with_column(gallery_blocks),
        theme=theme,
        force=force,
    )
    # Make the gallery body authoritative for the demo, even for existing pages.
    gallery_page.body = _as_stream_data(_with_column(gallery_blocks))
    gallery_page.save_revision().publish()
    if collection_name:
        collection = Collection.objects.filter(name=collection_name).first()
        if collection is not None and gallery_page.collection_id != collection.pk:
            gallery_page.collection = collection
            gallery_page.save()

    contact = data.get("contact") or {}
    contact_page = _ensure_page(
        home,
        ContactFormPage,
        contact.get("title", "Contact Us"),
        "contact-us",
        _with_column(_as_block_dicts(_fixture_blocks(contact.get("body"), load_image))),
        theme=theme,
        force=force,
    )
    _ensure_contact_fields(contact_page, force=force)
    if not contact_page.form_fields.exists():
        contact_page.form_fields.create(
            label="Your name", field_type="singleline", required=True, sort_order=1
        )
        contact_page.form_fields.create(
            label="Your email", field_type="email", required=True, sort_order=2
        )
        contact_page.form_fields.create(
            label="Your message", field_type="multiline", required=True, sort_order=3
        )


def _ensure_base_snippets(site):
    """Seed the site settings and footer text to match bakerydemo."""
    settings_obj = GenericSettings.load()
    settings_obj.github_url = "https://github.com/wagtail/wagtail"
    settings_obj.mastodon_url = "https://fosstodon.org/@wagtail"
    settings_obj.organisation_url = "https://wagtail.org/"
    settings_obj.save()

    site_settings = SiteSettings.for_site(site)
    site_settings.title_suffix = "The Wagtail Bakery"
    site_settings.save()

    if not FooterText.objects.exists():
        footer = FooterText(
            body="<p><i>\"If you read a lot you're well read / "
            "If you eat a lot you're well bread.\"</i></p>"
        )
        footer.save()


def _ensure_favicon(site, load_image, *, force=False):
    favicon = DaisyUIFavicon.objects.filter(site__isnull=True).first()
    if favicon is None:
        favicon = DaisyUIFavicon(site=None)

    if force or favicon.image_id is None:
        favicon.image = load_image("seeded-harvest-loaf")

    favicon.app_name = site.site_name or "The Wagtail Bakery"
    favicon.short_name = "Bakery"
    favicon.theme_color = "#c55302ff"
    favicon.background_color = "#ffffffff"
    favicon.display = "standalone"
    favicon.save()
    return favicon


def _ensure_page(
    parent,
    page_class,
    title,
    slug,
    body,
    *,
    theme=None,
    audience=None,
    denied="403",
    force=False,
):
    """Create or refresh a demo page and its seeded body."""
    existing = page_class.objects.child_of(parent).filter(slug=slug).first()

    if existing is None:
        page = page_class(title=title, slug=slug)
        parent.add_child(instance=page)
    else:
        page = existing.specific
        page.title = title

    if theme is not None:
        page.page_theme = theme

    crumbs = [
        {
            "type": "breadcrumbs",
            "value": {
                "items": [],
                "icon": None,
                "home_icon": None,
                "design": {},
                "audience": {},
            },
        }
    ]
    page.body = _as_stream_data(crumbs + (body or []))

    if audience:
        page.audience = _as_stream_data(
            [{"type": "audience", "value": {"audience": audience}}]
        )
    page.audience_denied = denied

    page.save()
    page.save_revision().publish()
    return page


#: Full-width design for seeded content: centred, capped at 7xl, with gutters.
_COLUMN_DESIGN = {
    "size": {
        "size": "",
        "width": {"width": "", "min_width": "", "max_width": "max-w-7xl"},
        "height": {"height": "", "min_height": "", "max_height": ""},
    },
    "spacing": {},
    "background": [],
    "border": {"border_width": None, "border_color": "", "border_style": ""},
    "padding": {
        "all_padding": "",
        "top": "",
        "right": "p-10",
        "bottom": "",
        "left": "p-10",
    },
    "margin": {
        "all_margins": "",
        "top": "",
        "right": "mx-auto",
        "bottom": "",
        "left": "mx-auto",
    },
    "box": {"rounded": "", "shadow": ""},
    "responsive": [],
}

#: Blocks that are meant to span the full screen width and stay top-level.
FULL_BLEED_TYPES = frozenset(
    {"hero", "carousel", "marquee", "mockup_browser", "mockup_window", "mockup_phone"}
)


def _column(*blocks):
    """Wrap content blocks in the centred 7xl column."""
    return {
        "type": "column",
        "value": {"content": list(blocks), "design": _COLUMN_DESIGN, "audience": {}},
    }


def _with_column(blocks):
    """Hoist full-bleed blocks out and wrap everything else in one column."""
    full_bleed = [b for b in blocks if b.get("type") in FULL_BLEED_TYPES]
    contained = [b for b in blocks if b.get("type") not in FULL_BLEED_TYPES]
    if not contained:
        return full_bleed
    return [*full_bleed, _column(*contained)]


def _ensure_form_page(parent, *, force=False):
    existing = (
        BreadSuggestionFormPage.objects.child_of(parent)
        .filter(slug="suggest-a-bread")
        .first()
    )

    if existing and not force:
        return existing
    if existing:
        existing.delete()

    page = BreadSuggestionFormPage(title="Suggest a bread", slug="suggest-a-bread")
    parent.add_child(instance=page)
    page.instance_model = "bread_suggestion"
    page.require_approval = True
    page.approval_field = "is_approved"
    page.submit_label = "Suggest a bread"
    page.submit_appearance = [("appearance", {"normal": {"color": "btn-primary"}})]
    page.success_body = [
        {
            "type": "rich_text",
            "value": {
                "text": (
                    "<p>Thanks for suggesting "
                    "{{ payload.submission.title }} — your suggestion is "
                    "awaiting review by an editor.</p>"
                )
            },
        }
    ]
    page.error_body = [
        {
            "type": "rich_text",
            "value": {"text": "<p>Please fix the errors below and submit again.</p>"},
        }
    ]
    page.save()
    page.save_revision().publish()

    if not page.form_fields.exists():
        page.form_fields.create(
            label="Title",
            field_type="singleline",
            required=True,
            sort_order=1,
            model_field="title",
        )
        page.form_fields.create(
            label="Description",
            field_type="multiline",
            required=False,
            sort_order=2,
            model_field="description",
        )
        page.form_fields.create(
            label="Attachment",
            field_type="file",
            required=False,
            sort_order=3,
        )
        # Interleave the fields with content blocks: a heading, the title field,
        # some rich text, then the description field.
        page.body = _as_stream_data(
            [
                {"type": "form_field", "value": "title"},
                {
                    "type": "rich_text",
                    "value": {"text": "<p>Tell us what bread we should bake next.</p>"},
                },
                {"type": "form_field", "value": "description"},
            ]
        )
        page.save()
        page.save_revision().publish()

    return page


def _set_suggest_bread_body(suggest_page, form_page):
    """Keep the landing page linked to its child suggestion form."""
    suggest_page.body = _as_stream_data(
        [
            {
                "type": "breadcrumbs",
                "value": {
                    "items": [],
                    "icon": None,
                    "home_icon": None,
                    "design": {},
                    "audience": {},
                },
            },
            *_with_column(
                [
                    {
                        "type": "rich_text",
                        "value": {
                            "text": ("<p>Tell us which bread we should bake next.</p>")
                        },
                    },
                    {
                        "type": "button",
                        "value": {
                            "text": "Open the suggestion form",
                            "icon": "arrow-right",
                            "icon_after": True,
                            "make_parent_clickable": False,
                            "destination": [{"type": "link_page", "value": form_page}],
                            "open_in_new_tab": False,
                            "design": {},
                            "audience": {},
                        },
                    },
                ]
            ),
        ]
    )
    suggest_page.save_revision().publish()


def _ensure_showcase(theme, home, *, force=False):
    confirm = _ensure_email_template(
        theme,
        "Account confirmation",
        "Confirm your account",
        "<p>Hello {{ recipient.email }}, please confirm your account.</p>"
        "<p>Your code is <strong>{{ payload.code }}</strong>.</p>",
        force=force,
    )
    reset = _ensure_email_template(
        theme,
        "Password reset",
        "Reset your password",
        "<p>Use this link to reset your password: "
        '<a href="{{ payload.password_reset_url }}">reset</a></p>',
        force=force,
    )
    _ensure_allauth_overrides(confirm, reset)
    _ensure_error_pages()

    _ensure_page(
        home,
        StandardPage,
        "Context and components",
        "context-and-components",
        _with_column(
            [
                {
                    "type": "rich_text",
                    "value": {
                        "text": (
                            "<p>Signed in as "
                            "<strong>{{ user.username|default:'anonymous' }}</strong>. "
                            "This page demonstrates context models, feedback blocks and "
                            "data-input blocks.</p>"
                        )
                    },
                },
                {
                    "type": "alert",
                    "value": {
                        "content": "<p>This is a DaisyUI alert block.</p>",
                        "color": "alert-success",
                        "style": "",
                        "direction": "",
                        "design": {},
                        "audience": {},
                    },
                },
                {
                    "type": "progress",
                    "value": {
                        "value": 60,
                        "maximum": 100,
                        "color": "progress-primary",
                        "label": "Progress",
                        "design": {},
                        "audience": {},
                    },
                },
                {
                    "type": "input",
                    "value": {
                        "label": "Your name",
                        "input_type": "text",
                        "name": "demo_name",
                        "placeholder": "Ada",
                        "value": "",
                        "required": False,
                        "helper_text": "A DaisyUI input block.",
                        "error_text": "",
                        "color": "",
                        "size": "",
                        "design": {},
                        "audience": {},
                    },
                },
            ]
        ),
        theme=theme,
        force=force,
    )

    _ensure_page(
        home,
        StandardPage,
        "Members only",
        "members-only",
        _with_column(
            [
                {
                    "type": "rich_text",
                    "value": {
                        "text": (
                            "<p>This page is limited to the "
                            "<em>Staff members</em> audience.</p>"
                        )
                    },
                }
            ]
        ),
        theme=theme,
        audience=["staff"],
        denied="403",
        force=force,
    )

    suggest_page = _ensure_page(
        home,
        SuggestBreadPage,
        "Suggest a bread",
        "suggest-bread",
        _with_column(
            [
                {
                    "type": "rich_text",
                    "value": {
                        "text": "<p>Tell us which bread we should bake next.</p>"
                    },
                }
            ]
        ),
        theme=theme,
        force=force,
    )
    form_page = _ensure_form_page(suggest_page, force=force)
    _set_suggest_bread_body(suggest_page, form_page)


def _action_value(
    action,
    *,
    text,
    target="",
    clickable=False,
    color="",
    size="",
    style="",
    confirm_text="",
    confirm_icon="",
    confirm_color="",
    confirm_style="",
    confirm_direction="",
):
    """Build an ``ActionBlock`` value (button subclass + optional confirmation)."""
    value = {
        "action": action,
        "target_expression": target,
        "button": {
            "text": text,
            "icon": "",
            "icon_after": True,
            "make_parent_clickable": clickable,
            "design": {
                "button_appearance": {
                    "normal": {"color": color, "size": size, "style": style}
                }
            },
            "audience": {},
        },
    }
    if confirm_text:
        value["confirmation"] = [
            {
                "type": "item",
                "value": {
                    "text": confirm_text,
                    "icon": confirm_icon,
                    "color": confirm_color,
                    "style": confirm_style,
                    "direction": confirm_direction,
                },
            }
        ]
    return value


def _dynamic_image(expression):
    return {
        "type": "image",
        "value": {
            "image": None,
            "image_source": "dynamic",
            "image_expression": expression,
            "design": {},
            "audience": {},
        },
    }


def _breads_feed():
    return _ensure_feed(
        "Breads feed",
        "bread",
        title="Breads",
        order_by="-name",
        page_size=12,
        layout="grid",
        layout_columns=2,
        empty_message="No breads yet.",
        item=[
            {
                "type": "card",
                "value": {
                    "content": [
                        _image("{{ bread.image }}", rendition="fill-180x180-c100"),
                        {
                            "type": "header",
                            "value": {
                                "text": "{{ bread.name }}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        {
                            "type": "text",
                            "value": {
                                "text": "Origin: {{ bread.origin }} · Type: {{ bread.bread_type }}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        {
                            "type": "action",
                            "value": _action_value(
                                "basket.add",
                                text="Add to basket",
                                target="{{ bread.pk }}",
                                color="btn-primary",
                                size="btn-sm",
                                confirm_text="Added to your basket",
                                confirm_icon="mdi:cart-plus",
                                confirm_color="alert-success",
                            ),
                        },
                        _card_link(
                            "{{ bread.url }}",
                            "View bread",
                            text="View",
                            clickable=False,
                        ),
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            }
        ],
    )


def _ensure_bread_generated_index(index):
    existing = BreadGeneratedPagesIndexPage.objects.child_of(index).first()
    if existing is not None:
        return existing
    page = BreadGeneratedPagesIndexPage(
        title="Generated bread pages",
        slug="generated-breads",
    )
    index.add_child(instance=page)
    return page


def _ensure_bread_index_page(home, theme, *, force=False):
    existing = BreadsIndexPage.objects.child_of(home).filter(slug="breads").first()
    if existing and not force:
        _ensure_bread_generated_index(existing)
        return existing
    if existing:
        existing.delete()
    page = BreadsIndexPage(title="Breads", slug="breads")
    home.add_child(instance=page)
    page.page_theme = theme
    page.introduction = "We feature outlandishly delicious breads sourced from every continent (except Antarctica)"
    bread_feed = _breads_feed()
    suggest_page = home.get_children().filter(slug="suggest-bread").first()
    page.body = _as_stream_data(
        [
            {
                "type": "breadcrumbs",
                "value": {
                    "items": [],
                    "icon": None,
                    "home_icon": None,
                    "design": {},
                    "audience": {},
                },
            },
            {
                "type": "button",
                "value": {
                    "text": "Bread calendar",
                    "icon": "",
                    "icon_after": True,
                    "make_parent_clickable": False,
                    "destination": [{"type": "link_url", "value": "/bread-calendar/"}],
                    "open_in_new_tab": False,
                    "design": {
                        "button_appearance": {"normal": {"color": "btn-outline"}}
                    },
                    "audience": {},
                },
            },
            {
                "type": "button",
                "value": {
                    "text": "Suggest a bread",
                    "icon": "",
                    "icon_after": True,
                    "make_parent_clickable": False,
                    "destination": (
                        [{"type": "link_page", "value": suggest_page}]
                        if suggest_page is not None
                        else []
                    ),
                    "open_in_new_tab": False,
                    "design": {
                        "button_appearance": {"normal": {"color": "btn-outline"}}
                    },
                    "audience": {},
                },
            },
            {
                "type": "feed",
                "value": {
                    "feed": bread_feed,
                    "design": {},
                    "audience": {},
                },
            },
        ]
    )
    page.save()
    page.save_revision().publish()
    _ensure_bread_generated_index(page)
    return page


def _ensure_bread_detail_template(home, index, theme, *, force=False):
    existing = (
        BreadDetailTemplate.objects.child_of(home).filter(detail_key="bread").first()
    )
    if existing and not force:
        existing.parent_page = index
        existing.body = _as_stream_data(_detail_body("bread"))
        existing.save()
        existing.save_revision().publish()
        return existing

    if existing:
        existing.delete()

    page = BreadDetailTemplate(title="Bread page design", detail_key="bread")
    home.add_child(instance=page)
    page.page_theme = theme
    page.parent_page = index
    page.context_bindings = _as_stream_data(
        [
            {
                "type": "binding",
                "value": {
                    "key": "bread",
                    "mode": "url",
                    "lookup_in": "path",
                    "lookup_field": "pk",
                    "lookup_pattern": r"[\w-]+",
                },
            }
        ]
    )
    page.body = _as_stream_data(_detail_body("bread"))
    page.save()
    page.save_revision().publish()
    return page


def _sync_bread_detail_pages():
    from wagtail_daisIE.detail_pages.bridges import sync_detail_page
    from wagtail_daisIE.detail_pages.registry import get_detail_page

    config = get_detail_page("bread")
    if config is None:
        return
    for bread in Bread.objects.all():
        sync_detail_page(config, bread)


def _ensure_detail_index(index_page, generated_class, key):
    """Create the admin-only generated index that holds detail pages."""
    existing = generated_class.objects.child_of(index_page).first()
    if existing is not None:
        return existing
    page = generated_class(title=f"Generated {key} pages", slug=f"generated-{key}s")
    index_page.add_child(instance=page)
    return page


def _ensure_detail_template(
    home, index_page, template_class, key, *, theme, force=False
):
    """Create the shared, non-navigable design page for a detail type."""
    existing = template_class.objects.child_of(home).filter(detail_key=key).first()
    if existing and not force:
        existing.parent_page = index_page
        existing.body = _as_stream_data(_detail_body(key))
        existing.save()
        existing.save_revision().publish()
        return existing
    if existing:
        existing.delete()
    page = template_class(title=f"{key.title()} page design", detail_key=key)
    home.add_child(instance=page)
    page.page_theme = theme
    page.parent_page = index_page
    page.context_bindings = _as_stream_data(
        [
            {
                "type": "binding",
                "value": {
                    "key": key,
                    "mode": "url",
                    "lookup_in": "path",
                    "lookup_field": "pk",
                    "lookup_pattern": r"[\w-]+",
                },
            }
        ]
    )
    page.body = _as_stream_data(_detail_body(key))
    page.save()
    page.save_revision().publish()
    return page


def _detail_body(key):
    headings = {
        "bread": ("{{ bread.name }}", "{{ bread.introduction }}"),
        "location": ("{{ location.name }}", "{{ location.introduction }}"),
        "recipe": ("{{ recipe.name }}", "{{ recipe.introduction }}"),
        "person": ("{{ person.name }}", "{{ person.introduction }}"),
        "author": ("{{ author.first_name }} {{ author.last_name }}", ""),
    }
    title_expr, intro_expr = headings.get(key, ("", ""))
    column_blocks = []
    if key == "bread":
        column_blocks = [
            (
                "text",
                {"text": "Origin: {{ bread.origin }}", "design": {}, "audience": {}},
            ),
            (
                "text",
                {"text": "Type: {{ bread.bread_type }}", "design": {}, "audience": {}},
            ),
        ]
    elif key == "location":
        column_blocks = [
            (
                "text",
                {
                    "text": "Address: {{ location.address }}",
                    "design": {},
                    "audience": {},
                },
            ),
            (
                "text",
                {
                    "text": "Location: {{ location.lat_long }}",
                    "design": {},
                    "audience": {},
                },
            ),
        ]
    elif key == "person":
        column_blocks = [
            (
                "text",
                {
                    "text": "Job title: {{ person.job_title }}",
                    "design": {},
                    "audience": {},
                },
            ),
        ]
    elif key == "recipe":
        column_blocks = [
            (
                "text",
                {
                    "text": "Published: {{ recipe.date_published }}",
                    "design": {},
                    "audience": {},
                },
            ),
            (
                "text",
                {"text": "Authors: {{ recipe.authors }}", "design": {}, "audience": {}},
            ),
        ]
    blocks = [
        (
            "breadcrumbs",
            {
                "items": [],
                "icon": None,
                "home_icon": None,
                "design": {},
                "audience": {},
            },
        ),
        (
            "hero",
            {
                "overlay": True,
                "full_width": True,
                "content": [
                    (
                        "header",
                        {
                            "text": title_expr,
                            "design": {
                                "typography": {
                                    "font_family": "heading",
                                    "font_size": "text-6xl",
                                    "font_weight": "font-normal",
                                    "line_height": "leading-tight",
                                    "text_color": "text-primary-content",
                                }
                            },
                            "audience": {},
                            "responsive": [{"breakpoint": "md", "value": "text-8xl"}],
                        },
                    ),
                    (
                        "text",
                        {
                            "text": intro_expr,
                            "design": {
                                "typography": {
                                    "text_color": "text-primary-content",
                                    "font_size": "text-xl",
                                }
                            },
                            "audience": {},
                        },
                    ),
                ],
                "design": {
                    "background": [
                        {
                            "type": "layer",
                            "value": {
                                "layer_type": "image",
                                "image": None,
                                "position": "center",
                                "size": "cover",
                            },
                        }
                    ],
                    "size": {"height": {"min_height": "min-h-[32rem]"}},
                },
                "alignment": {
                    "content_align": "items-end",
                    "content_justify": "justify-start",
                },
                "audience": {},
            },
        ),
    ]
    if column_blocks:
        blocks.append(
            ("column", {"content": column_blocks, "design": {}, "audience": {}})
        )
    return blocks


def _sync_detail_pages(key, model):
    """Generate one page per record for a configured detail type."""
    from wagtail_daisIE.detail_pages.bridges import sync_detail_page
    from wagtail_daisIE.detail_pages.registry import get_detail_page

    config = get_detail_page(key)
    if config is None:
        return
    for obj in model.objects.all():
        sync_detail_page(config, obj)


def _fixture_blocks(value, load_image):
    """Convert a bakerydemo block list (JSON string or list) to stream pairs."""
    if isinstance(value, str):
        value = json.loads(value or "[]")
    return _blocks_to_stream(value or [], load_image=load_image)


def _as_block_dicts(pairs):
    """Turn ``(type, value)`` pairs into the ``{"type", "value"}`` form."""
    return [{"type": block_type, "value": value} for block_type, value in pairs]


def _safe_image(load_image, key):
    if not key:
        return None
    try:
        return load_image(key)
    except Exception:
        return None


def _ensure_breads(data, load_image, *, force=False):
    countries = {
        name: Country.objects.get_or_create(title=name)[0]
        for name in data.get("countries", [])
    }
    bread_types = {
        name: BreadType.objects.get_or_create(title=name)[0]
        for name in data.get("bread_types", [])
    }
    ingredients = {
        name: BreadIngredient.objects.get_or_create(name=name)[0]
        for name in data.get("ingredients", [])
    }

    for spec in data.get("breads", []):
        bread, _created = Bread.objects.get_or_create(
            name=spec["name"],
            defaults={
                "introduction": spec.get("introduction", ""),
                "image": _safe_image(load_image, spec.get("image")),
                "origin": countries.get(spec.get("origin")),
                "bread_type": bread_types.get(spec.get("bread_type")),
                "added_on": date.fromisoformat(spec["added_on"]),
            },
        )

        bread.introduction = spec.get("introduction", "")
        bread.image = _safe_image(load_image, spec.get("image"))
        bread.origin = countries.get(spec.get("origin"))
        bread.bread_type = bread_types.get(spec.get("bread_type"))
        bread.added_on = date.fromisoformat(spec["added_on"])
        bread.body = _as_stream_data(
            _fixture_blocks(spec.get("body"), load_image)
        )
        bread.save()

        bread.ingredients.set(
            [
                ingredients[name]
                for name in spec.get("ingredients", [])
                if name in ingredients
            ]
        )


def _ensure_locations(data, load_image, *, force=False):
    for spec in data.get("locations", []):
        location, _created = Location.objects.get_or_create(
            name=spec["name"],
            defaults={
                "introduction": spec.get("introduction", ""),
                "image": _safe_image(load_image, spec.get("image")),
                "address": spec.get("address", ""),
                "lat_long": spec.get("lat_long") or "0,0",
            },
        )

        location.introduction = spec.get("introduction", "")
        location.image = _safe_image(load_image, spec.get("image"))
        location.address = spec.get("address", "")
        location.lat_long = spec.get("lat_long") or "0,0"
        location.save()

        location.operating_days.all().delete()

        for day_spec in spec.get("opening_hours", []):
            day = location.operating_days.create(
                day=day_spec["day"],
                closed=day_spec.get("closed", False),
            )
            for slot in day_spec.get("slots", []):
                day.time_slots.create(
                    opening_time=slot["opening"],
                    closing_time=slot["closing"],
                )


def _people_by_key(data):
    """Map fixture person keys (``roberta-johnson``) to ``Person`` instances."""
    mapping = {}
    for spec in data.get("people", []):
        name = f"{spec['first_name']} {spec['last_name']}"
        person = Person.objects.filter(name=name).first()
        if person is not None:
            mapping[spec["key"]] = person
    return mapping


def _ensure_recipes(data, load_image, *, force=False):
    """Seed the recipes, including their backstory and instruction bodies."""
    if Recipe.objects.exists() and not force:
        return
    if force:
        Recipe.objects.all().delete()

    people = _people_by_key(data)
    for spec in data.get("recipes", []):
        published = spec.get("date_published")
        recipe = Recipe.objects.create(
            name=spec["name"],
            subtitle=spec.get("subtitle", ""),
            introduction=spec.get("introduction", ""),
            recipe_headline=spec.get("recipe_headline", ""),
            date_published=date.fromisoformat(published) if published else None,
        )
        recipe.backstory = _as_stream_data(
            _fixture_blocks(spec.get("backstory"), load_image)
        )
        recipe.body = _as_stream_data(_fixture_blocks(spec.get("body"), load_image))
        recipe.save()
        for author_key in spec.get("authors", []):
            person = people.get(author_key)
            if person is not None:
                recipe.recipe_person_relationship.create(person=person)


def _ensure_people(data, load_image, *, force=False):
    """Seed the staff snippets that back the People section."""
    if Person.objects.exists() and not force:
        return
    if force:
        Person.objects.all().delete()

    for spec in data.get("people", []):
        person = Person.objects.create(
            name=f"{spec['first_name']} {spec['last_name']}",
            job_title=spec.get("job_title", ""),
            introduction=spec.get("introduction", ""),
            image=_safe_image(load_image, spec.get("image")),
        )
        for link in spec.get("social", []):
            person.social_links.create(platform=link["platform"], url=link["url"])


def _ensure_section_feed(
    name,
    context_model,
    *,
    title,
    order_by,
    url_name,
    page_size=12,
    layout="grid",
    layout_columns=3,
    item=None,
    filters=None,
):
    """A simple list feed: one linked card per record, keyed by context model."""
    key = context_model
    title_field = "first_name" if context_model == "author" else "name"
    if item is None:
        item = [
            {
                "type": "card",
                "value": {
                    "content": [
                        _dynamic_image(f"{{{{ {key}.image }}}}"),
                        {
                            "type": "header",
                            "value": {
                                "text": f"{{{{ {key}.{title_field} }}}}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        {
                            "type": "text",
                            "value": {
                                "text": f"{{{{ {key}.introduction|default:'' }}}}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        _card_link(f"{{{{ {key}.url }}}}", f"View {title.lower()}"),
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            }
        ]
    return _ensure_feed(
        name,
        context_model,
        title=title,
        order_by=order_by,
        page_size=page_size,
        layout=layout,
        layout_columns=layout_columns,
        empty_message=f"No {title.lower()} yet.",
        item=item,
        filters=filters,
    )


def _section_feed_body(feed_name):
    """Body for a section index: a header plus its Feed block."""
    feed = Feed.objects.filter(name=feed_name).first()
    if feed is None:
        return _with_column([])
    return _with_column(
        [
            {"type": "feed", "value": {"feed": feed, "design": {}, "audience": {}}},
        ]
    )


def _ensure_feed(
    name,
    context_model,
    *,
    title=None,
    order_by="-pk",
    page_size=6,
    layout="grid",
    layout_columns=3,
    layout_gap="gap-4",
    infinite=False,
    empty_message="Nothing to show yet.",
    item=None,
    filters=None,
    submit_appearance=None,
):
    feed, _ = Feed.objects.update_or_create(
        name=name,
        defaults={
            "title": title if title is not None else name,
            "context_model": context_model,
            "order_by": order_by,
            "page_size": page_size,
            "layout": layout,
            "layout_columns": layout_columns,
            "layout_gap": layout_gap,
            "infinite": infinite,
            "empty_message": empty_message,
        },
    )
    feed.filters = _as_stream_data([("filter", value) for value in (filters or [])])
    feed.submit_appearance = _as_stream_data(submit_appearance or [])
    feed.item = _as_stream_data(item or [])
    feed.save()
    return feed


def _wire_section_feeds(home, *, force=False):
    """Give each section index its Feed body once the feeds exist."""
    mapping = [
        (AuthorsIndexPage, "Authors feed"),
        (LocationsIndexPage, "Locations feed"),
        (RecipesIndexPage, "Recipes feed"),
        (PeopleIndexPage, "People feed"),
    ]
    for page_class, feed_name in mapping:
        page = page_class.objects.child_of(home).first()
        if page is None:
            continue

        page.body = _as_stream_data(_section_feed_body(feed_name))
        page.save_revision().publish()


def _ensure_data_pages(theme, home, *, force=False):
    _ensure_section_feed(
        "Authors feed",
        "author",
        title="Authors",
        order_by="last_name",
        url_name="Author",
    )
    _ensure_section_feed(
        "Locations feed",
        "location",
        title="Locations",
        order_by="name",
        url_name="Location",
        page_size=12,
        layout="grid",
        layout_columns=2,
        item=[
            {
                "type": "card",
                "value": {
                    "content": [
                        _image("{{ location.image }}", rendition="fill-300x200-c75"),
                        {
                            "type": "header",
                            "value": {
                                "text": "{{ location.name }}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        _card_link("{{ location.url }}", "View location"),
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            }
        ],
    )
    _ensure_section_feed(
        "Recipes feed",
        "recipe",
        title="Recipes",
        order_by="-date_published",
        url_name="Recipe",
        page_size=12,
        layout="list",
        item=[
            {
                "type": "card",
                "value": {
                    "content": [
                        {
                            "type": "header",
                            "value": {
                                "text": "{{ recipe.name }}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        {
                            "type": "text",
                            "value": {
                                "text": "{{ recipe.introduction }}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        {
                            "type": "text",
                            "value": {
                                "text": "{{ recipe.date_published }} · {{ recipe.authors }}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        _card_link("{{ recipe.url }}", "View recipe"),
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            }
        ],
    )
    _ensure_section_feed(
        "People feed",
        "person",
        title="People",
        order_by="name",
        url_name="Person",
    )
    basket_feed = _ensure_feed(
        "Basket feed",
        "basket",
        title="Basket",
        order_by="",
        page_size=20,
        empty_message="Your basket is empty.",
        item=[
            {
                "type": "card",
                "value": {
                    "content": [
                        {
                            "type": "header",
                            "value": {
                                "text": "{{ basket.name }}",
                                "design": {},
                                "audience": {},
                            },
                        },
                        {
                            "type": "action",
                            "value": _action_value(
                                "basket.remove",
                                text="Remove",
                                target="{{ basket.pk }}",
                                color="btn-outline",
                                size="btn-sm",
                            ),
                        },
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            }
        ],
    )

    _ensure_page(
        home,
        BasketPage,
        "Basket",
        "basket",
        _with_column(
            [
                {
                    "type": "rich_text",
                    "value": {
                        "text": (
                            "<p>You have <strong>{{ basket_count }}</strong> bread(s) "
                            "in your basket.</p>"
                        )
                    },
                },
                {
                    "type": "feed",
                    "value": {"feed": basket_feed, "design": {}, "audience": {}},
                },
                {
                    "type": "action",
                    "value": _action_value(
                        "basket.clear",
                        text="Clear basket",
                        color="btn-warning",
                        size="btn-sm",
                        confirm_text="Your basket is now empty",
                        confirm_icon="mdi:basket-off",
                        confirm_color="alert-warning",
                    ),
                },
            ]
        ),
        theme=theme,
        force=force,
    )

    _ensure_page(
        home,
        CalendarPage,
        "Bread calendar",
        "bread-calendar",
        _with_column(
            [
                {
                    "type": "rich_text",
                    "value": {
                        "text": "<p>Pick a day to see which breads were added.</p>"
                    },
                },
                {
                    "type": "calendar",
                    "value": {
                        "context_model": "bread",
                        "date_field": "added_on",
                        "event": [
                            {
                                "type": "header",
                                "value": {
                                    "text": "{{ bread.name }}",
                                    "design": {},
                                    "audience": {},
                                },
                            },
                            {
                                "type": "text",
                                "value": {
                                    "text": "Added {{ bread.added_on }}",
                                    "design": {},
                                    "audience": {},
                                },
                            },
                            {
                                "type": "action",
                                "value": _action_value(
                                    "basket.add",
                                    text="Add",
                                    target="{{ bread.pk }}",
                                    color="btn-primary",
                                    size="btn-sm",
                                ),
                            },
                        ],
                        "limit": 200,
                        "empty_message": "No breads to show.",
                        "design": {},
                        "audience": {},
                    },
                },
            ]
        ),
        theme=theme,
        force=force,
    )


def _card_link(expression, label, *, text="", clickable=True):
    return (
        "button",
        {
            "text": text,
            "label": label,
            "icon": "",
            "icon_after": True,
            "make_parent_clickable": clickable,
            "destination": [("link_dynamic", expression)],
            "open_in_new_tab": False,
            "design": {},
            "audience": {},
        },
    )


def _image(expression=None, *, image=None, rendition="fill-180x180-c100"):
    return (
        "image",
        {
            "image": image,
            "image_source": "dynamic" if expression else "static",
            "image_expression": expression or "",
            "rendition": rendition,
            "caption": "",
            "attribution": "",
            "design": {},
            "audience": {},
        },
    )


def _home_heading(text, size, *, text_color=None, md=None, lg=None):
    typography = {
        "font_family": "heading",
        "font_size": size,
        "font_weight": "font-normal",
        "line_height": "leading-tight",
    }
    if text_color:
        typography.update({"text_color": text_color})
    responsive = [
        {"breakpoint": bp, "value": v} for bp, v in (("md", md), ("lg", lg)) if v
    ]
    return (
        "header",
        {
            "text": text,
            "design": {"typography": typography},
            "responsive": responsive,
            "audience": {},
        },
    )


def _home_body(data, home, blog_index, load_image):
    """Compose the home body: hero card, paragraph, then the blog feed."""
    spec = data["home"]
    hero = spec.get("hero") or {}

    hero_image = None
    if hero.get("image"):
        try:
            hero_image = load_image(hero["image"])
        except Exception:
            hero_image = None

    background = [
        (
            "layer",
            {
                "layer_type": "gradient",
                "gradient_shape": "linear",
                "gradient_angle": 0,
                "gradient_stops": [
                    {"bg_color": "#000000", "position": 0},
                    {"bg_color": "#00000000", "position": 100},
                ],
            },
        )
    ]
    if hero_image is not None:
        background.append(
            (
                "layer",
                {
                    "layer_type": "image",
                    "image": hero_image,
                    "position": "center",
                    "size": "cover",
                    "repeat": False,
                },
            )
        )

    content = [
        (
            "header",
            {
                "text": hero.get("heading") or spec.get("title", "Home"),
                "design": {
                    "typography": {
                        "text_color": "text-primary-content",
                        "font_family": "heading",
                        "font_weight": "font-normal",
                        "font_size": "text-4xl",
                        "line_height": "leading-tight",
                    }
                },
                "audience": {},
                "responsive": [{"breakpoint": "md", "value": "text-6xl"}],
            },
        )
    ]
    if hero.get("lead"):
        content.append(
            (
                "text",
                {
                    "text": hero["lead"],
                    "design": {
                        "typography": {
                            "text_color": "text-primary-content",
                            "font_family": "heading",
                            "font_weight": "font-normal",
                            "font_size": "text-2xl",
                        }
                    },
                    "audience": {},
                    "responsive": [{"breakpoint": "md", "value": "text-3xl"}],
                },
            )
        )
    if hero.get("cta_text"):
        cta_page = None
        cta_slug = hero.get("cta_page")
        if cta_slug:
            cta_page = home.get_children().filter(slug=cta_slug).first()
        destination = [("link_page", cta_page or blog_index)]
        content.append(
            (
                "button",
                {
                    "text": hero["cta_text"],
                    "icon": "",
                    "icon_after": True,
                    "make_parent_clickable": False,
                    "destination": destination,
                    "open_in_new_tab": False,
                    "design": {
                        "button_appearance": {"normal": {"color": "btn-primary"}}
                    },
                    "audience": {},
                },
            )
        )

    # Home-specific feeds
    home_breads = _ensure_feed(
        "Home breads feed",
        "bread",
        title="Breads",
        order_by="pk",
        page_size=3,
        layout="grid",
        layout_columns=1,
        empty_message="No breads yet.",
        item=[
            (
                "card",
                {
                    "content": [
                        _image("{{ bread.image }}", rendition="fill-180x180-c100"),
                        (
                            "header",
                            {"text": "{{ bread.name }}", "design": {}, "audience": {}},
                        ),
                        (
                            "text",
                            {
                                "text": "Origin: {{ bread.origin }} · Type: {{ bread.bread_type }}",
                                "design": {},
                                "audience": {},
                            },
                        ),
                        _card_link("{{ bread.url }}", "View bread"),
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            )
        ],
    )

    home_locations = _ensure_feed(
        "Home locations feed",
        "location",
        title="Locations",
        order_by="pk",
        page_size=3,
        layout="grid",
        layout_columns=1,
        empty_message="No locations yet.",
        item=[
            (
                "card",
                {
                    "content": [
                        _image("{{ location.image }}", rendition="fill-300x200-c75"),
                        (
                            "header",
                            {
                                "text": "{{ location.name }}",
                                "design": {},
                                "audience": {},
                            },
                        ),
                        _card_link("{{ location.url }}", "View location"),
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            )
        ],
    )

    home_blog = _ensure_feed(
        "Home blog feed",
        "blog_post",
        title="Blog",
        order_by="-date_published",
        page_size=6,
        layout="grid",
        layout_columns=3,
        empty_message="No posts yet.",
        item=[
            (
                "card",
                {
                    "content": [
                        _image("{{ blog_post.image }}", rendition="fill-250x320-c100"),
                        (
                            "header",
                            {
                                "text": "{{ blog_post.title }}",
                                "design": {},
                                "audience": {},
                            },
                        ),
                        _card_link("{{ blog_post.url }}", "Read more"),
                    ],
                    "design": {},
                    "alignment": {},
                    "audience": {},
                },
            )
        ],
    )

    lead = spec.get("lead") or {}
    lead_image = load_image(lead["image"]) if lead.get("image") else None
    lead_title = lead.get("title", "")
    lead_text = lead.get("text", "")

    promo_content = [
        (
            "image",
            {
                "image": lead_image,
                "image_source": "static",
                "image_expression": "",
                "rendition": "fill-590x413-c100",
                "caption": "",
                "attribution": "",
                "design": {
                    "margin": {"top": "mt-16"},
                },
                "audience": {},
            },
        ),
        (
            "rich_text",
            {
                "text": f"<h2>{lead_title}</h2>{lead_text}",
                "design": {
                    "background": [
                        {
                            "type": "layer",
                            "value": {
                                "layer_type": "color",
                                "color": "bg-primary",
                            },
                        }
                    ],
                    "typography": {"text_color": "text-primary-content"},
                    "padding": {"all_padding": "p-8"},
                },
                "audience": {},
            },
        ),
    ]

    promo = (
        "layout_item",
        {
            "content": [
                (
                    "stack_inline",
                    {
                        "content": promo_content,
                        "design": {},
                        "audience": {},
                    },
                )
            ],
            "design": {"basis": "basis-1/2"},
            "audience": {},
        },
    )

    breads_item = (
        "layout_item",
        {
            "content": [
                _home_heading("Breads", "text-4xl", md="text-5xl"),
                ("feed", {"feed": home_breads, "design": {}, "audience": {}}),
                (
                    "button",
                    {
                        "text": "View more of breads",
                        "icon": "",
                        "destination": [
                            ("link_page", home.get_children().get(slug="breads"))
                        ],
                        "open_in_new_tab": False,
                        "design": {},
                        "audience": {},
                    },
                ),
            ],
            "design": {"basis": "basis-1/2"},
            "audience": {},
        },
    )

    paragraph = _blocks_to_stream(spec["body"], load_image=load_image)

    hero_content = (
        "column_inline",
        {
            "content": content,
            "design": {
                "spacing": {"all": "gap-8"},
            },
            "alignment": {
                "content_align": "items-center",
                "content_justify": "justify-center",
            },
            "audience": {},
        },
    )

    body = [
        (
            "hero",
            {
                "overlay": True,
                "full_width": True,
                "content": [hero_content],
                "design": {
                    "background": background,
                    "size": {"height": {"min_height": "min-h-screen"}},
                },
                "alignment": {
                    "content_align": "items-start",
                    "content_justify": "justify-start",
                },
                "audience": {},
            },
        ),
        (
            "row",
            {
                "content": [breads_item, promo],
                "design": _section_design("bg-base-100"),
                "alignment": {},
                "wrap": "flex-wrap",
                "audience": {},
            },
        ),
        _column(*paragraph),
        (
            "column",
            {
                "content": [
                    _home_heading("Locations", "text-4xl", md="text-6xl"),
                    ("feed", {"feed": home_locations, "design": {}, "audience": {}}),
                ],
                "design": _section_design("bg-base-300"),
                "audience": {},
            },
        ),
        (
            "column",
            {
                "content": [
                    _home_heading("Blog", "text-4xl", md="text-8xl", lg="text-9xl"),
                    ("feed", {"feed": home_blog, "design": {}, "audience": {}}),
                ],
                "design": _section_design("bg-base-100"),
                "audience": {},
            },
        ),
    ]
    return body


class Command(BaseCommand):
    help = (
        "Create demo content from demo/fixtures/content.json: homepage, blog index, "
        "posts, author snippets, themes, menus, error pages, email templates, feeds, "
        "notification audiences and an admin user (idempotent)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Recreate demo content even if it already exists.",
        )

    def handle(self, *args, **options):
        force = options["force"]
        data = _load_content()

        collection_names = {int(k): v for k, v in data["collections"].items()}

        # Themes first.
        light_theme = _ensure_theme("light", default=True, force=force)
        dark_theme = _ensure_theme(
            "dark",
            prefers_dark=True,
            colors=DARK_MODE_DEFAULT_COLORS,
            force=force,
        )
        bakery_theme = _ensure_theme("bakery", colors=BAKERY_COLORS, force=force)
        self.stdout.write(self.style.SUCCESS("Ensured default light and dark themes."))

        # Seed the bridge template before posts are published so the
        # page_published bridge has somewhere to render to.
        _ensure_email_template(
            light_theme,
            "Blog post published",
            "New bread: {{ payload.title }}",
            "<h2>{{ payload.title }}</h2><p>{{ payload.subtitle }}</p>"
            '<p><a href="{{ payload.url }}">Read the post</a></p>',
            force=force,
        )

        from wagtail.models import Site as WagtailSite

        site = WagtailSite.objects.filter(is_default_site=True).first()
        if site is None:
            from wagtail.models import Page

            root = Page.get_first_root_node()
            site = WagtailSite.objects.create(
                hostname="localhost",
                port=8000,
                root_page=root,
                is_default_site=True,
                site_name="The Wagtail Bakery",
            )

        home = HomePage.objects.live().first()
        if home is None:
            from wagtail.models import Page

            root = Page.get_first_root_node()
            # Wagtail's ``wagtailcore`` data migration creates a placeholder
            # page at ``root/home``. It is not a HomePage, so it must go before
            # the real homepage can claim that slug.
            for placeholder in root.get_children().exact_type(Page):
                if placeholder.slug == "home":
                    placeholder.delete()

            home = HomePage(
                title=data["home"].get("title", "Home"),
                slug="home",
                hero_text="Welcome to the bakery",
                hero_cta="See our breads",
            )
            root.add_child(instance=home)
            home.save_revision().publish()

        # Pin the demo site so seeded settings resolve at the dev server URL.
        site.hostname = "localhost"
        site.port = 8000
        site.root_page = home
        site.site_name = site.site_name or "The Wagtail Bakery"
        site.save()

        User = get_user_model()
        user, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@example.com",
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
                "first_name": "Admin",
                "last_name": "Example",
            },
        )
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.set_password("changeme")
        user.save()
        self.stdout.write(
            self.style.SUCCESS(
                f"Admin user 'admin' / 'changeme' "
                f"({'created' if created else 'updated, password reset'})."
            )
        )

        UserProfile.objects.get_or_create(
            user=user,
            defaults={
                "theme": "light",
                "dismissibles": {
                    "help": True,
                    f"whats-new-in-wagtail-{wagtail.VERSION[0]}.{wagtail.VERSION[1]}": True,
                    "editor-guide": True,
                },
            },
        )

        users_by_username: dict[str, AbstractUser] = {user.username: user}
        image_cache: dict[str, Image] = {}

        def load_image(image_key: str) -> Image:
            spec = data["images"][image_key]
            return _wagtail_image_from_spec(
                spec,
                collection_names=collection_names,
                cache=image_cache,
                users_by_username=users_by_username,
                default_user=user,
            )

        existing_index = (
            BlogIndexPage.objects.child_of(home).filter(slug="blog").first()
        )
        if existing_index and not force:
            blog_index = existing_index
            self.stdout.write("Blog index already exists; skipping blog tree creation.")
            person_by_key: dict[str, Author] = {}
        else:
            if existing_index and force:
                existing_index.delete()
            index_spec = data["blog_index"]
            blog_index = BlogIndexPage(
                title=index_spec["title"],
                slug=index_spec["slug"],
                seo_title=index_spec.get("seo_title", ""),
                introduction=index_spec.get("introduction", ""),
                image=load_image(index_spec["image"]),
                show_in_menus=True,
            )
            home.add_child(instance=blog_index)
            blog_index.save_revision().publish()

            person_by_key: dict[str, Author] = {}
            for pdata in data["people"]:
                person = Author(
                    first_name=pdata["first_name"],
                    last_name=pdata["last_name"],
                    job_title=pdata["job_title"],
                    image=load_image(pdata["image"]),
                )
                person.save()
                person.save_revision().publish()
                person_by_key[pdata["key"]] = person

            for spec in data["posts"]:
                bp = BlogPage(
                    title=spec["title"],
                    slug=spec["slug"],
                    subtitle=spec.get("subtitle", ""),
                    introduction=spec.get("introduction", ""),
                    image=load_image(spec["image"]),
                    body=_as_stream_data(
                        [
                            *_blocks_to_stream(spec["body"], load_image=load_image),
                        ]
                    ),
                    date_published=date.fromisoformat(spec["date_published"]),
                )
                blog_index.add_child(instance=bp)
                for author_key in spec["authors"]:
                    bp.blog_person_relationship.create(person=person_by_key[author_key])
                for tag_name in spec["tags"]:
                    bp.tags.add(tag_name)
                bp.save_revision().publish()

            blog_index.page_theme = bakery_theme
            blog_feed = _ensure_feed(
                "Blog feed",
                "blog_post",
                title="Blog",
                order_by="-date_published",
                page_size=6,
                layout="list",
                empty_message="No posts yet.",
                filters=[
                    {
                        "key": "blog_post:tag",
                        "button_appearance": {
                            "normal": {"color": "btn-primary", "size": "btn-sm"}
                        },
                    },
                    {
                        "key": "blog_post:author",
                        "button_appearance": {
                            "normal": {"color": "btn-secondary", "size": "btn-sm"}
                        },
                    },
                    {
                        "key": "blog_post:published",
                        "input_design": {"typography": {"font_size": "text-sm"}},
                        "label_design": {
                            "typography": {"font_weight": "font-semibold"}
                        },
                    },
                ],
                submit_appearance=[
                    ("appearance", {"normal": {"color": "btn-primary"}})
                ],
                item=[
                    {
                        "type": "card",
                        "value": {
                            "content": [
                                _image(
                                    "{{ blog_post.image }}",
                                    rendition="fill-322x247-c100",
                                ),
                                {
                                    "type": "header",
                                    "value": {
                                        "text": "{{ blog_post.title }}",
                                        "design": {},
                                        "audience": {},
                                    },
                                },
                                {
                                    "type": "text",
                                    "value": {
                                        "text": "{{ blog_post.introduction }}",
                                        "design": {},
                                        "audience": {},
                                    },
                                },
                                {
                                    "type": "text",
                                    "value": {
                                        "text": "{{ blog_post.date_published }} · {{ blog_post.authors }}",
                                        "design": {},
                                        "audience": {},
                                    },
                                },
                                _card_link("{{ blog_post.url }}", "Read more"),
                            ],
                            "design": {},
                            "alignment": {},
                            "audience": {},
                        },
                    },
                ],
            )
            blog_index.body = _as_stream_data(
                [
                    {
                        "type": "feed",
                        "value": {"feed": blog_feed, "design": {}, "audience": {}},
                    }
                ]
            )
            blog_index.save_revision().publish()

            self.stdout.write(self.style.SUCCESS("Created blog index and posts."))

        # Keep home and the blog tree on one theme so navigation is consistent
        # (and independent of whether the tree was just created).
        blog_index.page_theme = bakery_theme
        blog_index.save()
        for post in BlogPage.objects.descendant_of(blog_index):
            post.page_theme = bakery_theme
            post.save()

        home.page_theme = bakery_theme
        home.page_design = _as_stream_data(
            [("defaults", {"text": {"typography": {"font_family": "heading"}}})]
        )
        home.save()

        _ensure_base_snippets(site)
        _ensure_favicon(site, load_image, force=force)
        _ensure_section_pages(home, bakery_theme, data, load_image, force=force)

        # Demo navigation + footer.
        _ensure_newsletter_audience()

        # The footer is rendered by the footer template + FooterText snippet;
        # remove any stale "Footer" menu from previous seeds.
        DaisyUIMenu.objects.filter(name="Footer").delete()

        _ensure_showcase(light_theme, home, force=force)

        # Detail-page designs must exist before the snippets are created: the
        # post_save bridge resolves its template page on every save.
        detail_sets = (
            (
                "location",
                LocationsIndexPage,
                LocationGeneratedPagesIndexPage,
                LocationDetailTemplate,
                Location,
            ),
            (
                "recipe",
                RecipesIndexPage,
                RecipeGeneratedPagesIndexPage,
                RecipeDetailTemplate,
                Recipe,
            ),
            (
                "person",
                PeopleIndexPage,
                PersonGeneratedPagesIndexPage,
                PersonDetailTemplate,
                Person,
            ),
        )
        for (
            detail_key,
            index_model,
            generated_model,
            template_model,
            _model,
        ) in detail_sets:
            index_page = index_model.objects.child_of(home).first()
            if index_page is None:
                continue
            _ensure_detail_index(index_page, generated_model, detail_key)
            _ensure_detail_template(
                home,
                index_page,
                template_model,
                detail_key,
                theme=bakery_theme,
                force=force,
            )

        index = _ensure_bread_index_page(home, light_theme, force=force)
        _ensure_bread_detail_template(home, index, light_theme, force=force)
        _ensure_breads(data, load_image, force=force)
        _ensure_locations(data, load_image, force=force)
        _ensure_recipes(data, load_image, force=force)
        _ensure_people(data, load_image, force=force)

        _sync_bread_detail_pages()
        for (
            detail_key,
            _index_model,
            _generated_model,
            _template_model,
            model,
        ) in detail_sets:
            _sync_detail_pages(detail_key, model)

        _ensure_data_pages(light_theme, home, force=force)
        _wire_section_feeds(home, force=force)

        _ensure_menu(
            "Main navigation",
            layout="navbar",
            force=force,
            menu_theme=bakery_theme,
            main_container_design=[
                (
                    "main_container",
                    {
                        "spacing": {
                            "all": "gap-4",
                        }
                    },
                )
            ],
            end_container_design=[
                (
                    "end_container",
                    {
                        "margin": {"left": "ml-10"},
                        "spacing": {
                            "all": "gap-2",
                        },
                    },
                )
            ],
            item_design=[
                (
                    "item",
                    {
                        "typography": {
                            "text_color": "text-base-content",
                        }
                    },
                )
            ],
            branding=[
                (
                    "branding",
                    {
                        "wordmark": {
                            "text": site.site_name,
                            "design": {
                                "typography": {
                                    "font_family": "heading",
                                    "font_size": "text-2xl",
                                    "line_height": "leading-tight",
                                    "font_weight": "font-normal",
                                    "text_color": "text-base-content",
                                }
                            },
                        },
                        "destination": [{"type": "link_page", "value": home}],
                        "open_in_new_tab": False,
                    },
                )
            ],
            alt_menu_theme=dark_theme,
            show_theme_toggle=True,
            body=_nav_body(home),
        )

        # The home body references the seeded feeds, so compose it last.
        home.body = _as_stream_data(_home_body(data, home, blog_index, load_image))
        home.save_revision().publish()

        self.stdout.write(
            self.style.SUCCESS(
                "Homepage updated with body content; themes and menus created."
            )
        )
