# Wagtail DaisyUI Interface Editor

<p>
  <a href="https://github.com/baldwinboy/wagtail-daisIE/actions/workflows/test.yml?branch=main">
    <img src="https://github.com/baldwinboy/wagtail-daisIE/actions/workflows/test.yml/badge.svg?branch=main" alt="CI — lint &amp; tests" />
  </a>
</p>

Create reusable [DaisyUI](https://daisyui.com/) themes through Wagtail, apply
them to pages, and build navigation menus from the same block components.

## Links

- [Documentation](https://github.com/baldwinboy/wagtail-daisIE/blob/main/README.md)
- [Developer docs](docs/architecture.md)
- [CSS pipeline](docs/assets.md)
- [Emails](docs/emails.md)
- [Context models](docs/context-models.md)
- [Error pages](docs/error-pages.md)
- [Forms](docs/forms.md)
- [Approval workflows](docs/approval.md)
- [Data components](docs/data-components.md)
- [Block visibility](docs/visibility.md)
- [Block palettes](docs/block-palettes.md)
- [htmx](docs/htmx.md)
- [Notifications](docs/notifications.md)
- [django-allauth](docs/allauth.md)
- [Allauth pages](docs/allauth-pages.md)
- [Changelog](https://github.com/baldwinboy/wagtail-daisIE/blob/main/CHANGELOG.md)
- [Contributing](https://github.com/baldwinboy/wagtail-daisIE/blob/main/CONTRIBUTING.md)

## Supported versions

This package supports Wagtail 7.3 and up, and all [compatible versions of Python and Django](https://docs.wagtail.org/en/stable/releases/upgrading.html#compatible-django-python-versions).

## Installation

```bash
uv add wagtail-daisIE
poetry add wagtail-daisIE
pip install wagtail-daisIE
```

Install every optional feature with extras:

```bash
uv add "wagtail-daisIE[notifications,allauth,allauth_emails,blocks]"
# or: pip install "wagtail-daisIE[notifications,allauth,allauth_emails,blocks]"
```

### 1. Add to `INSTALLED_APPS`

The core apps are required; `notifications`, `allauth_ui` and `allauth_emails`
are opt-in and need their extras (see below).

```python
# myproject/settings.py
INSTALLED_APPS = [
    # Required.
    "wagtail_daisIE",
    "wagtail_daisIE.assets",
    "wagtail_daisIE.menus",
    "wagtail_daisIE.feeds",
    "wagtail_daisIE.errors",
    # Optional (each requires its extra).
    "wagtail_daisIE.notifications",
    "wagtail_daisIE.allauth_ui",
    "wagtail_daisIE.allauth_emails",
    # ...
    "wagtail",
    # ...
    "wagtail.contrib.table_block",
    # ...
    "django_htmx",  # htmx integration (feeds/action forms/newsletter)
    # ...
    "colorfield",
    # ...
    "django_tailwind_cli",  # For unsafe TailwindCSS compilation in middleware
]
```

Extras: `notifications` (emails, audiences, campaigns), `allauth`
(django-allauth pages/emails) and `blocks` (`draftail-text-utils` and the local
Tailwind compiler). `allauth_emails` pulls in both `notifications` and
`allauth`.

### 2. Run migrations

```bash
python manage.py migrate
```

Blocks are serialised in migrations by a stable registry key rather than a
frozen block tree, which keeps migrations small and `makemigrations` fast.
Runtime behaviour (the editor, revisions, previews, fixtures) is unchanged. If
you add blocks to a page model, regenerate migrations as usual
(`python manage.py makemigrations <your_apps>`). See
[docs/migrations.md](docs/migrations.md) for the key/rename contract, the
upgrade procedure and data guarantees.

### 3. Compile Tailwind CSS at request time

The stylesheet is compiled from the classes rendered into each page. Add the
middleware, the artifact URLs and the single stylesheet tag:

```python
# settings.py
MIDDLEWARE += [
    "django_htmx.middleware.HtmxMiddleware",
    "wagtail_daisIE.middleware.TailwindCSSMiddleware",
]

INSTALLED_APPS += ["django_tailwind_cli"]
TAILWIND_CLI_USE_DAISY_UI = True
TAILWIND_CLI_DAISY_UI_SOURCE = "plugin"

# urls.py
urlpatterns += [
    path("daisie/tailwind/", include("wagtail_daisIE.tailwindcss.urls")),
]
```

```django
{% load wagtail_daisIE_tags %}
<head>
    {% daisyui_all_themes_css daisyui_theme %}
    {% daisyui_jit_placeholder %}
</head>
```

`{% daisyui_jit_placeholder %}` emits the committed
`daisie-base.css` link, the JIT placeholder, a per-page JSON config and the
`tailwind_jit.js` module. The middleware stores the page input in the shared
cache and fills the config; the browser fetches or compiles the stylesheet and
injects it into `#daisyui-jit-styles`. CSS is never written into the HTML by
Python.

The base stylesheet is built with the minimal input in
`src/wagtail_daisIE/tailwind/input.css`:

```bash
just build-css
```

Compilation modes:

- local `django_tailwind_cli` (blocking on WSGI, background executor on ASGI);
- Celery when installed and a broker is configured;
- HTTP or WebSocket compiler via `TAILWIND_CSS_API`;
- browser-side HTTP/WS when the API has no token.

```python
TAILWIND_CSS_API = {
    "url": "https://css.example/compile",
    "transport": "http",  # or "websocket"
    "token": "",  # Python-only; never rendered into HTML
    "timeout": 30,
}
```

Every compiler API URL carries a Python-generated `nonce` query parameter.
Python appends it before the final request; browser API configs receive the
finished URL and never generate or append a nonce. A fresh nonce is generated
for every Python request and every browser API config. Existing query
parameters are preserved and any previous `nonce` is replaced. The API must
validate single use.

The browser dispatches `daisie:tailwind-pending`,
`daisie:tailwind-ready` and `daisie:tailwind-error` on `document`. Artifact
URLs are content-addressed and immutable. Use a shared cache (Redis/DB) in
multi-process deployments. Remote APIs need the appropriate CORS and
`connect-src` policy. See [docs/assets.md](docs/assets.md) for the full mode
matrix, Celery/ASGI behavior, validation and failure handling.

The htmx script is opt-out: `{% daisie_htmx %}` (default on) renders it, and
`WAGTAIL_DAISIE_HTMX = False` disables the integration. See
[docs/htmx.md](docs/htmx.md).

## Quick start

### Create a theme

In the Wagtail admin, open **Design → Themes** and create a theme. Configure:

- **Name** — a unique identifier (used as the `data-theme` value).
- **Set as default** / **Set as default dark theme** — fallbacks.
- **Color scheme** — `light`, `dark`, or `normal`.
- **Colors** — primary, secondary, accent, neutral, base surfaces, semantic colors.
- **Border radii**, **Sizes**, **Effects** — DaisyUI design tokens.
- **Background** — solid, gradient, or image layers.
- **Fonts** — font families by role (`heading`, `body`, `subheading`, `code`, or
  custom) with fallbacks, base font size and line height.
- **Font CDNs** — stylesheet links for webfonts (e.g. Google Fonts).

### Use the page mixin

`StyledPageMixin` adds a theme, per-page background layers, and a content body
`StreamField` to any Wagtail page:

```python
from wagtail_daisIE.pages import StyledPageMixin


class MyPage(StyledPageMixin):
    content_panels = (
        StyledPageMixin.content_panels
        + [
            # Add any custom panels here
        ]
    )
```

This mixin adds:

- `page_theme` — a `ForeignKey(DaisyUITheme)` (defaults to the default theme).
- `page_background` — background layers that override the theme for this page.
- `body` — a `StreamField` of content blocks.
- `get_daisyui_theme()` — returns `page_theme` or the default theme.
- Context variables `daisyui_theme` and `daisyui_page_background_css`.

### Render the theme in your templates

```html
{% load wagtailcore_tags wagtail_daisIE_tags %}
<!DOCTYPE html>
<html{% if daisyui_theme %} data-theme="{{ daisyui_theme.name }}"{% endif %}>
    <head>
        {% daisyui_all_themes_css daisyui_theme %}
        {% daisyui_theme_script %}
        {% daisie_htmx %}
        {% daisyui_icon_assets %}
        {% daisyui_jit_placeholder %}
    </head>
    <body{% if daisyui_page_background_css %} style="background: {{ daisyui_page_background_css }}"{% endif %}>
        {% daisie_messages %}
        {% block content %}{% endblock %}
    </body>
</html>
```

`{% daisyui_all_themes_css theme %}` emits the active theme plus every other
configured theme, so theme toggles always have variables. The JIT placeholder
is filled by `tailwind_jit.js`; `TailwindCSSMiddleware` only injects the
per-page config. This is the only stylesheet hook needed.
`{% daisyui_theme_script %}` persists the visitor's theme choice and
`{% daisie_messages %}` renders action confirmations as DaisyUI alerts.

## Menus

`DaisyUIMenu` is a reusable snippet rendered with the `{% daisyui_menu %}` tag.
Menus reuse the same blocks as page bodies, so content components behave
identically in both contexts.

```django
{% load wagtail_daisIE_tags %}
{% daisyui_menu "Main navigation" %}
{% daisyui_menu "Footer" css_class="bg-base-200" %}
```

Each menu has:

- **Layout** — `navbar`, `footer`, `sidebar`, `horizontal`, or `vertical`.
- **Branding** — a logo and/or wordmark, optionally wrapped in one destination
  link (page, URL, document, email, or phone).
- **Search** — an optional search box with configurable URL, parameter, and
  placeholder.
- **Theme** — a `menu_theme` (falls back to the default theme) plus an optional
  light/dark toggle.
- **Item defaults** (`item_design`) — default typography, background, spacing,
  size, border and box styles applied to every top-level item. Each item's own
  settings are appended on top, so per-block design still wins.
- **Menu items** — links, buttons, search boxes, inline cards, accordions, link
  lists, headers, text, and newsletters.

## Reusable blocks

A **Reusable block** (**Design → Reusable blocks**) is a saved, admin-designed
section of page content. Import it anywhere page content is allowed — pages,
forms, menus and feed item cards — with a **Reusable block** block. It is a live
reference: editing the saved entry updates every place that imports it. Entries
cannot contain other entries, so references never recurse. Emails have their own
**Reusable content** entries (**Emails → Reusable content**) holding MJML
components. See [docs/reusable-blocks.md](docs/reusable-blocks.md).

## Blocks and design

Design primitives live in `wagtail_daisIE.base_blocks` and are composed into the
public blocks in `wagtail_daisIE.blocks`. Every themed block resolves a
`block_css` class string from the page's category defaults, any menu item
defaults and its own design. Only the page defaults reach descendants; a
block's own design styles that block, and menu item defaults stop at the
top-level item.

Any block with a `typography` group (a `TypographyBlock`) exposes a **Font
family** picker populated from the current theme's font-family roles. The stored
value is the role (or custom name) and renders as `font-<role>`.

Custom blocks should subclass `DaisieStructBlock`/`DaisieStreamBlock` (the
`Themed*` bases already do) so they are serialised compactly; see
[docs/extending.md](docs/extending.md) and [docs/migrations.md](docs/migrations.md).

## Audience restrictions

Content blocks expose an `audience` field so editors can restrict content.
Audiences are declared in settings and evaluated at render time.

```python
# mysite/settings/base.py
WAGTAIL_DAISIE_AUDIENCE_RULES = {
    "adults": {"label": "Adults", "rule": "home.audience.is_adult"},
    "verified": {"label": "Verified users", "rule": "home.audience.is_verified"},
}
```

```python
# mysite/home/audience.py
def is_adult(request):
    user = getattr(request, "user", None)
    return bool(user and user.is_authenticated and getattr(user, "age", 0) >= 18)
```

Each rule is a dotted path to a callable invoked as `rule(request)` returning a
boolean. Selecting multiple audiences is a logical **OR**. If
`WAGTAIL_DAISIE_AUDIENCE_RULES` is empty, the audience field is hidden.

For campaigns (which have no request) a rule may also declare a `queryset`
returning a User queryset — see [docs/notifications.md](docs/notifications.md).

## Context models and dynamic content

Expose project models so authors can reference them from any block:

```python
WAGTAIL_DAISIE_CONTEXT_MODELS = {
    "user": {"label": "Current user", "model": "users.User", "source": "request.user"},
    "meeting": {
        "label": "Meeting",
        "model": "meetings.Meeting",
        "source": "url",
        "lookup_field": "slug",
        "url_source": "get_absolute_url",
    },
}
```

Then use `{{ user.first_name }}`, `{{ meeting.url }}` in text, rich text,
**Image** blocks (dynamic source) and **link** destinations. Pages can pin a
value to a specific instance or resolve it from the URL; saved bindings render
without background requests. `search_fields` controls the admin chooser's
search. Full guide: [docs/context-models.md](docs/context-models.md).

## Data components

Render project data and trigger actions with reusable components:

- **Feeds** — a snippet (Design → Feeds) that lists a context model with
  admin-designed item cards, typed filters (choice/multi, boolean, date, date
  range, price range, search), AJAX filtering and optional infinite scroll. Feeds use page-based URLs: Load more appends the next page, a real Previous link works without JavaScript, and changing filters or layout resets to page 1. Each filter can bound its rendered choices with `choice_limit` (default 100; autocomplete default 20).
  Each feed has a friendly **Title** for the CMS and a unique **Internal name**
  that is filled in from the title until edited. Block **visibility** lets
  editors control content with a switch or a model-context condition, including
  per feed item and calendar event. See [docs/visibility.md](docs/visibility.md).
- **Action** — a struct of a themed button and an optional confirmation alert
  that posts to a developer-defined action (`WAGTAIL_DAISIE_ACTIONS`), e.g.
  *Add to basket*. Inside a card it can make the whole card clickable.
- **Action form** — one `<form>` of data-input blocks that posts to a
  developer-defined action, with an inline/reload/navigate behaviour. Ideal for
  several independent mini-forms on one page (e.g. a tabbed settings page).
- **Calendar** — a [Cally](https://cally.dev) date picker showing each day's
  events as designed cards.

```python
WAGTAIL_DAISIE_ACTIONS = {
    "basket.add": {
        "label": "Add to basket",
        "handler": "myapp.actions.add_to_basket",
    },
}
```

```python
# urls.py
(path("daisie/", include("wagtail_daisIE.dynamic.urls")),)
```

Full guide: [docs/data-components.md](docs/data-components.md).

## Emails and notifications

Build responsive MJML emails from the same design primitives and edit them in
Wagtail, with `{{ payload.* }}` placeholders and an admin help panel listing
what's available:

- Emails: [docs/emails.md](docs/emails.md)
- Bridges, audiences and scheduled campaigns:
  [docs/notifications.md](docs/notifications.md)
- django-allauth pages, forms and email overrides:
  [docs/allauth.md](docs/allauth.md)

```python
WAGTAIL_DAISIE_NOTIFICATION_BRIDGES = {
    "booking_requested": {
        "label": "Booking requested",
        "template": "Booking requested",
        "signal": "myapp.signals.booking_requested",
        "sender": "myapp.models.MeetingRequest",
    },
}
```

## Form pages

`DaisieFormPage` renders DaisyUI forms, links each input to a model field,
styles inputs and labels individually, and can create a configured model
instance from a submission (with an optional approval flag, success/error
bodies and a success redirect). See [docs/forms.md](docs/forms.md).

## Error pages

`ErrorPage` snippets provide themed bodies for supported HTTP statuses. Wire
Django's handlers in the root URL configuration; audience-gated pages can also
render the 403 snippet directly and redirect denied visitors to any link
destination. See [docs/error-pages.md](docs/error-pages.md).

**Breaking change:** the legacy `audience_denied_page` field has been removed.
Existing page-only redirects are not migrated automatically; re-select the
target in the new **Redirect link** field after upgrading.

## Icons

Icons are stored as `"<prefix>:<name>"` (e.g. `mdi:home`) or as raw CSS classes
(e.g. `fa-solid fa-home`). Four providers ship with the package:

| Provider | Prefix example | Notes |
|----------|----------------|-------|
| `wagtail` | `wagtail:home` | Built-in Wagtail admin icons, rendered inline. |
| `iconify` | `mdi:home` | On-demand icons from Iconify (cached server-side). |
| `font` | `fa6-solid:house` | Any webfont rendered via CSS classes. |
| `custom` | `brand:mark` | A project-supplied IconifyJSON or name-to-SVG manifest. |

Icon sources are managed under **Design → Icon Sources**. Render an icon with
`{% daisyui_icon value %}` and include provider assets with
`{% daisyui_icon_assets %}` (or the `icon_assets` context processor).

```python
from wagtail import hooks


@hooks.register("register_icon_providers")
def register_icon_providers(providers):
    return providers + [MyIconProvider()]
```

## Template tags

| Tag | Type | Output |
|-----|------|--------|
| `{% daisyui_theme_css theme %}` | Inclusion | Inline `<style>` with color/radius/size/effect variables |
| `{% daisyui_theme_inline_css theme %}` | Simple | Raw theme CSS string |
| `{% daisyui_theme_background_css theme %}` | Inclusion | Inline `<style>` for background layers |
| `{% daisyui_theme_background_inline_css theme %}` | Simple | Raw background CSS string |
| `{% daisyui_theme_font_css theme %}` | Inclusion | Inline `<style>` with `--font-*` variables and typography defaults |
| `{% daisyui_theme_font_cdns theme %}` | Inclusion | `<link>` tags for font CDNs |
| `{% daisyui_theme_full_css theme %}` | Inclusion | Font CDNs + colors + background + fonts |
| `{% daisyui_theme_full_inline_css theme %}` | Simple | Raw combined CSS string |
| `{% daisyui_all_themes_css theme %}` | Inclusion | Inline CSS for every theme, including the active one |
| `{% daisyui_jit_placeholder %}` | Simple | Base CSS link, JIT placeholder, JSON config and client script |
| `{% daisyui_theme_script %}` | Simple | Script tag that persists the theme choice |
| `{% daisie_htmx %}` | Simple | Script tag for htmx (when `WAGTAIL_DAISIE_HTMX` is on) |
| `{% daisie_messages %}` | Inclusion | Renders Django messages as DaisyUI alerts |
| `{% daisyui_menu "Name" %}` | Inclusion | Renders a `DaisyUIMenu` snippet |
| `{% daisyui_icon value %}` | Simple | Renders a stored icon value |
| `{% daisyui_email_icon value %}` | Simple | Rendering-safe data-URI icon image for email |
| `{% daisyui_icon_assets %}` | Inclusion | Provider scripts/styles for `<head>` |
| `{{ item\|is_active:request }}` | Filter | Whether a menu item points at the current path |

## Settings

Styling needs `{% daisyui_jit_placeholder %}` plus
`wagtail_daisIE.middleware.TailwindCSSMiddleware` (see
[Installation](#3-compile-tailwind-css-at-request-time)). Everything else is
optional:

```python
# settings.py
WAGTAIL_DAISIE_ICONS = {
    "iconify": {
        "api": "https://api.iconify.design",  # or a self-hosted API
        "mode": "cached-svg",  # or "component"
        "collections": ["mdi", "fa6-solid", "lucide"],
        "timeout": 3,
    },
    "cache_timeout": 604800,
}

WAGTAIL_DAISIE_AUDIENCE_RULES = {
    "adults": {"label": "Adults", "rule": "home.audience.is_adult"},
}

WAGTAIL_DAISIE_CONTEXT_MODELS = {
    "user": {"label": "Current user", "model": "users.User", "source": "request.user"},
}

WAGTAIL_DAISIE_NOTIFICATION_BRIDGES = {
    "booking_requested": {
        "label": "Booking requested",
        "template": "Booking requested",
        "signal": "myapp.signals.booking_requested",
        "sender": "myapp.models.MeetingRequest",
    },
}

# Requires the [allauth] extra.
WAGTAIL_DAISIE_ALLAUTH_UI = True

WAGTAIL_DAISIE_ACTIONS = {
    "basket.add": {"label": "Add to basket", "handler": "myapp.actions.add"},
}

# htmx integration (default on; requires django_htmx + HtmxMiddleware).
WAGTAIL_DAISIE_HTMX = True
WAGTAIL_DAISIE_HTMX_VERSION = 2

# Feed page bounds (defaults shown).
WAGTAIL_DAISIE_FEED_MAX_LIMIT = 1000
WAGTAIL_DAISIE_FEED_MAX_OFFSET = 1_000_000

# Optional: remote CSS compiler. When unset, django_tailwind_cli is used.
TAILWIND_CSS_API = {
    "url": "https://css.example/compile",
    "transport": "http",  # or "websocket"
    "token": "",  # Python-only; never sent to the browser
    "timeout": 30,
}

# Fallback compiler timeout in seconds (default 30).
TAILWIND_CSS_TIMEOUT = 30

# Background/artifact settings (defaults shown).
WAGTAIL_DAISIE_TAILWIND_ARTIFACT_TTL = 604800
WAGTAIL_DAISIE_TAILWIND_ERROR_TTL = 300
WAGTAIL_DAISIE_TAILWIND_EXECUTOR_WORKERS = 2
WAGTAIL_DAISIE_TAILWIND_CELERY_TASK = (
    "wagtail_daisIE.tailwindcss.tasks.compile_tailwind_css"
)
WAGTAIL_DAISIE_TAILWIND_POLL_INTERVAL = 250
WAGTAIL_DAISIE_TAILWIND_POLL_MAX_INTERVAL = 2000
WAGTAIL_DAISIE_TAILWIND_POLL_TIMEOUT = 60000

# Optional: self-hosted Cally for the calendar block.
WAGTAIL_DAISIE_CALLY_URL = "https://unpkg.com/cally@0.9.2"
```

## Demo

The `demo/` project is a DaisyUI-styled Wagtail site. Run it with `just demo`
(migrate, load data, collect static, runserver) or load only the data with
`just load_initial_data`.

The loader reads `demo/fixtures/content.json` and
`demo/fixtures/media/original_images/`, then seeds related snippets
programmatically, including themes, menus, 403/404/500 error pages, email
templates, notification audiences and feeds. It is idempotent (use `--force` to
recreate content). See
[`demo/fixtures/README.md`](demo/fixtures/README.md) for the fixture schema.

The demo wires the 403, 404 and 500 handlers. Since `just demo` enables
`DEBUG=True`, check the designed 404 and 500 responses with non-debug settings;
the audience-gated 403 renders directly in either mode.

The demo also showcases the notification, context-model, form and allauth
features:

- **Context and components** page — context models plus feedback/data-input
  blocks.
- **Members only** page — audience-gated with a
  [designed 403 error page](docs/error-pages.md#audience-gated-pages).
- **Suggest a bread** — a `DaisieFormPage` that creates an unapproved
  `BreadSuggestion` for review; approving it runs an
  [approval workflow](docs/approval.md) that creates the `Bread` (and its
  generated detail page).
- **Newsletter** in the footer — posts to the Daisie subscribe endpoint and
  populates the *Newsletter* audience.
- **Breads and basket** — a `Model list` of the `Bread` model with an
  *Add to basket* action button, a session basket list, and a *Clear basket*
  action (a cart parallel).
- **Bread calendar** — the breads grouped by `added_on` in a Cally calendar.
- **Blog feed** — the blog index renders a filterable feed (tag/author/date) of
  live posts with AJAX pagination.
- **Blog post published** — a notification bridge emailing that audience.
- **Account pages** at `/accounts/` — DaisyUI allauth pages and emails, with
  sample *Account confirmation* and *Password reset* email templates.
- Admin user `admin` / `changeme`.

### Draftail rich text (`draftail_text_utils`)

The `blocks` extra integrates
[draftail-text-utils](https://pypi.org/project/draftail-text-utils/) so the
rich-text editor's colour palette, font family, font size and alignment are
driven by the active DaisyUI theme: colours via
`wagtail_daisIE.utils.get_draftail_color_palette` and fonts/URLs via the
`demo.draftail_palette` bridge.

Install the extra with `uv sync --dev --extra blocks` (the dev environment
already includes it).


## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/](docs/architecture.md).

```bash
just install     # Install Python and Node.js dependencies
just demo        # Run the demo site
just test        # Run tests
just lint        # Run all linters
```

## License

`wagtail-daisIE` is licensed under the BSD 3-Clause License.
