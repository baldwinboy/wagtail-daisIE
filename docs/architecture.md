# Architecture

This document maps the package for developers and AI agents.

## Layers

```
choices/        Plain constants: Tailwind/DaisyUI class choices
base_blocks/    Reusable design primitives and the block CSS pipeline
                (compact.py = registry-key block serialization for migrations)
blockref.py     Stable block registry keys + RegisteredBlock resolver
blocks/         Public block composition built on base_blocks
                (reusable.py = live reference to a saved ReusableBlock snippet)
models/         DaisyUITheme + theme orderables/fields + ReusableBlock (core app)
assets/         DaisyUIIconSource, DaisyUIFavicon snippets + view sets
menus/          DaisyUIMenu snippet + view set
feeds/          Feed snippet, data blocks + view set
icons/          Icon provider registry, chooser field/block/widget
dynamic/        Context models, dynamic image/link values, resolution,
                actions (code only; see `action_blocks.py`)
detail_pages/   ModelDetailPage/ModelDetailTemplate + post_save/pre_delete
                bridges (see docs/detail-pages.md)
approval/       Approval workflow registry + pre_save/post_save bridges
favicon/        Public manifest.json / browser-config.xml / favicon.ico views
notifications/  Email templates, bridges, audiences, campaigns, email_blocks/
forms/          DaisieFormPage, the DaisyUI form builder and the field-type
                registry (`WAGTAIL_DAISIE_FORM_FIELD_TYPES`, uploads via a
                handler)
errors/         Admin-designable error pages and Django handlers
allauth_ui/     Opt-in DaisyUI templates for allauth pages and forms
allauth_emails/ Opt-in AllauthEmailOverride snippets (see docs/allauth.md)
help.py         In-admin "DaisyUI Editor Guide": index + per-topic pages
help_reference.py  Generates the guide's block reference from the registries
templates/      Block, tag, admin and preview templates
middleware.py   TailwindCSSMiddleware: transport + JIT injection
tailwindcss/    Oxide-compatible candidate parser and runtime compiler
static/.../css/tailwind/  Frontend CSS sources bundled by the compiler
```

## Apps and migrations

The distribution is one package split into per-feature apps (core,
`assets`, `menus`, `feeds`, `errors`, `notifications`, `allauth_ui`,
`allauth_emails`), each with its own `migrations/` and explicit `label`.
`notifications`, `allauth_ui` and `allauth_emails` are opt-in:
`notifications` and `allauth_emails` are extra-installed (see the README), and
the optional view sets are guarded with `apps.is_installed()` in
`wagtail_hooks.py`. Register all apps in `INSTALLED_APPS` before project apps
(and before `allauth`).

### Block serialization in migrations

Blocks subclassing `DaisieStructBlock`/`DaisieStreamBlock`
(`base_blocks/compact.py`) are registered under a stable key in
`blockref.py` and written to migrations as
`("wagtail_daisIE.blockref.RegisteredBlock", ["<key>"], {})` rather than an
expanded `block_lookup` tree. This keeps migrations small and fast; keys are
stable across moves within a package and are frozen with `Meta.migration_key`
before a rename. Runtime (admin, revisions, telepath, rendering, fixture
loading) is unaffected. See [migrations.md](migrations.md).

### `dynamic/`

`registry.py` parses `WAGTAIL_DAISIE_CONTEXT_MODELS`; `resolvers.py` resolves
request/URL/fixed values and dynamic expressions (including the URL scheme
allow-list); `mixins.py` injects the values into page and block contexts;
`blocks.py`/`forms.py` provide the per-page binding chooser; `feeds.py`
implements typed filters and feed rendering; `action_blocks.py` defines the
Action struct (a normal button subclass plus a confirmation alert) and the
**Action form** struct (`ActionFormBlock`) that collects data-input blocks and
posts them to an action; `actions.py` + `urls.py` + `views.py` run
developer-defined actions and serve feed slices. The views branch on
[`django-htmx`](htmx.md)'s `request.htmx`: the action view returns an inline
alert fragment, a client redirect (`HX-Redirect`) or a page refresh, and
`feed_items` returns the swappable feed **body fragment**. This package is
code-only: the `Feed` model lives in the `feeds` app and the Feed/Calendar
blocks in `feeds/blocks_data.py`.

### `tailwindcss/` / `middleware.py`

`tailwindcss/_extractor.py` ports Tailwind's Oxide candidate grammar.
`tailwindcss/compiler.py` builds and compiles the input stylesheet.
`tailwindcss/artifacts.py` stores content-addressed input/output/error entries
in the shared cache; `views.py` and `urls.py` serve them.
`tailwindcss/validators.py` rejects unsafe or malformed CSS.
`tailwindcss/api.py` parses the HTTP/WS API setting and owns Python HTTP calls.
`tailwindcss/executor.py` runs bounded ASGI background work.
`tailwindcss/tasks.py` provides the optional Celery task.
`tailwindcss/orchestration.py` resolves the WSGI/ASGI/Celery/API/cache mode and
builds the per-page JSON config. `tailwindcss/placeholder.py` owns the tag
markup and config injection.

`middleware.py` (`TailwindCSSMiddleware`) is transport-only: it decodes the
response, asks orchestration for a plan and injects the JSON config. CSS is
never inserted into the response. Non-200 error pages are processed; htmx
fragments get a prepended config script that `tailwind_jit.js` observes.
See [assets.md](assets.md).

### `detail_pages/`

`registry.py` parses `WAGTAIL_DAISIE_DETAIL_PAGES`; `models.py` provides the
abstract `ModelDetailPage` and `ModelDetailTemplate` page types; `bridges.py`
connects `post_save`/`pre_delete` receivers (wired in `apps.py`) that create,
update and delete a generated page for each model record. Deletion runs in
`pre_delete` because a `GenericRelation` cascade fires outside Wagtail's page
tree bookkeeping.

### `approval/`

`registry.py` parses `WAGTAIL_DAISIE_APPROVAL_WORKFLOWS`, resolving each source
model and handler lazily; `bridges.py` connects a `pre_save` receiver that
snapshots the approval field and a `post_save` receiver that runs the project
handler once on `False → True`, recording the result in `converted_field` for
idempotency. Bridges connect in core `AppConfig.ready()` inside `try/except`.
See [approval.md](approval.md).

### `favicon/`

`views.py` serves the manifest, `browserconfig.xml` and `favicon.ico` for the
active `DaisyUIFavicon` snippet (`models/favicon.py`); `urls.py` wires them up.
The snippet tag `{% daisyui_favicon %}` renders the `<link>`/`<meta>` tags into
the document head.

### `allauth_ui/`

Opt-in DaisyUI templates for django-allauth's account pages. The package never
ships a `base.html` to be shadowed: `templates/allauth/layouts/base.html`
extends `WAGTAIL_DAISIE_ALLAUTH_BASE_TEMPLATE` (defaulting to the package's own
`wagtail_daisIE/allauth/base.html` chrome), so a project can point allauth at
its own site chrome. `context_processors.py` maps the allauth base template back
to the template that extends it, which keeps parent-base detection working for
subclasses. `wagtail_daisIE/allauth/base.html` is a bare DaisyUI shell — it
deliberately has no page body of its own. `models.py`/`blocks.py` provide the
`AllauthPageOverride` snippet and its `auth_form`/`auth_field` blocks;
`catalogue.py` discovers account views/forms; `sync.py` + the
`check_allauth_templates` command keep the per-template overrides in sync with
allauth. See [allauth-pages.md](allauth-pages.md).

### `notifications/`

`placeholders.py` renders `{{ ... }}` expressions (Django engine, autoescape,
tags left literal); `context.py` builds the built-in context;
`email_rendering.py` turns an `EmailTemplate` into subject/HTML/text;
`mjml.py` + `email_blocks/` provide the MJML component blocks; `bridges.py`
dispatches events; `registry.py`/`conf.py` read bridge settings; `campaigns.py`
sends audiences; `models.py` holds `EmailTemplate`, `Audience`,
`AudienceMember`, `EmailCampaign` and `CampaignRecipientLog`. The allauth
email overrides live in the `allauth_emails` app (`allauth.py`,
`catalogue.py`).


### `choices/`

Pure data: `DAISYUI_BG_COLOR_CHOICES`, `FONT_SIZE_CHOICES`, `PADDING_CHOICES`,
etc. No Django imports beyond `gettext`.

Each constant is a `choicelist.ChoiceList` — a callable `list` that
deconstructs to a short registry key, `get_choice_list("<KEY>")`. Wagtail stores
a callable `choices` argument by reference, so the option lists stay out of the
frozen StreamField `block_lookup` in migrations instead of being written out
verbatim. Add new constants as `ChoiceList(...)` assigned to a module-level name
(the key must be unique); model fields, which Django materialises from an
iterable, are passed a plain zero-arg function returning the list. The test
`tests/core/test_choice_lists.py` enforces this. The sibling `blockref.py`
applies the same "store a key, not the definition" idea to whole blocks; see
[Block serialization in migrations](#block-serialization-in-migrations).

### `base_blocks/`

Design primitives that can be composed into any block:

- `size.py` — width/height/size and media aspect.
- `box.py` — padding, margin, border, rounded corners, shadow, spacing.
- `background.py` — `TextBackgroundBlock` (solid colour; email-only).
- `typography.py` — `TypographyBlock` (colour, font family, size, weight,
  alignment, line height, letter spacing, underline + colour/thickness, and
  `hover`/`active` states via `TypographyStateBlock`).
- `background_layer.py` — `BackgroundStreamBlock`/`BackgroundLayerBlock`:
  solid/image/gradient layers used by all web design composites (rendered as an
  inline `block_style`) and for page/menu/allauth backgrounds.
- `audience.py` — `AudienceBlock` plus `evaluate_audience`.
- `link.py` — `LinkDestinationBlock`, `AbstractLinkBlock`, `link_url`.
- `markup.py` — `InlineMarkupBlock` + `render_inline_markup`/
  `strip_inline_markup` for rudimentary inline markup.
- `design.py` — the design composites (`DesignBlock`, `TypographyDesignBlock`,
  `MenuItemDesignBlock`, `MainDesignBlock`, ...) and the `Themed*Block` bases
  that produce `block_css` and `audience_allowed`.
- `compact.py` — `CompactBlockMetaclass`/`CompactBlockMixin` and the
  `DaisieStructBlock`/`DaisieStreamBlock` bases that serialise blocks as
  registry keys in migrations (see
  [Block serialization in migrations](#block-serialization-in-migrations)).
- `storage.py` — `SparseStructValueMixin`: omits default-valued struct fields
  from the stored JSON while `to_python` restores them at runtime.
- `css.py` — pure functions that turn design values into class strings, plus
  `merge_block_css`.
- `mjml.py` — email counterpart of `css.py`: turns design values into literal
  CSS declarations for MJML output (see [emails.md](emails.md)).
- `fields.py` — `ColorChoiceBlock`, `FontFamilyChoiceBlock`.
- `widgets.py`, `utils.py` — helpers.

### `blocks/`

Composes `base_blocks` into editor-facing blocks: `content.py` (`ContentBlock`),
`content_blocks.py` (`PAGE_CONTENT_BLOCKS`), `cards.py`, `inline.py`, `link.py`,
`layout.py`, `layout_components.py` (hero, drawer, stack, aura, indicator, mask,
dropdown, swap, tabs, carousel, pagination, FAB, filter, join), `display.py`
(badge, tag badge list, kbd, divider, avatar, stat, countdown, skeleton,
text-rotate, chat, timeline, diff, hover-gallery/3d), `mockups.py`,
`breadcrumbs.py`, `marquee.py`,
`media.py`, `spaced.py`, `accordion.py`, `blockquote.py`, `menu_items.py`. The
package `__init__` imports the heavy composition modules lazily to avoid an
import cycle with `dynamic.action_blocks` (cards and menus both expose the Action
block). Cards may contain an Action block, and either a button or an action can
set `make_parent_clickable` to turn the whole card into its click target.

### Child palettes and lazy containers

`palettes.py` names the child-block sets containers accept (`inline`,
`inline_layout`, `layout`, `dropdown`, `marquee`). `stream.py` provides
`PaletteStreamBlock`, which resolves its children from that registry on first
access, caches them for that block instance, and serialises as a stable
`RegisteredBlock`. Resolution stays lazy because derived palettes import block
modules that construct other palette streams. The palettes are finite:
full layouts contain inline counterparts only, and inline counterparts contain
inline elements. See [block-palettes.md](block-palettes.md) for the exact
palette of each container and for the restricted blocks.

`TabItemBlock` carries an optional `icon`, `key` and `audience`, and its
`content` stream uses the `tab_content` palette, so a tab can hold full
tab-safe layout content (row, column, grid, layout item), data blocks and inline
counterparts. The tab strip
is rendered as DaisyUI `label.tab` controls containing a hidden radio, which
keeps the icon/label visible while remaining pure CSS; the radio group is scoped
per enclosing block id (the same `block.id` convention used by inputs, drawer,
modal, etc.).

## The `block_css` pipeline

1. A block's `Meta` declares a `design` field made of primitives.
2. `ThemedBlock.get_context` calls `build_design_css(value["design"])` to get a
   space-separated class string, then combines it with the page's own category
   channel (`container_css`, `text_css`, `button_css` or `media_css`) and any
   menu item defaults. The `design.background` stream is rendered separately
   into `block_style` (`background: …`).
3. The block template receives `block_css` (into `class`) and `block_style`
   (into `style`).

Only the page category channel survives into child contexts. A block's own
design and menu item defaults style the current element and are not written
back, so nested blocks do not duplicate the parent's padding, background or
border. Tab panels, reusable wrappers and calendar event cards follow the same
boundary: their own design is scoped to the rendered element and is not passed
to the content they contain.

Menu defaults use this: `DaisyUIMenu.get_item_css()` returns the classes for
`item_design`, and `menu_block.html` wraps the layout in
`{% with menu_default_css=menu_item_css menu_default_style=menu_item_style %}`.
Each top-level item receives those defaults; `ThemedBlock.get_context` then
clears both channels before rendering the item's descendants.

## Page rendering

`StyledPageMixin` adds `page_theme`, `page_background`, `page_design`,
`main_design`, and `body`. Its `get_context` injects `daisyui_theme`,
`daisyui_page_background_css`, `daisyui_main_css`/`daisyui_main_style` (resolved
from the page's `main_design`, falling back to the theme's) and the
per-category default channels (`container_css`, `text_css`, `button_css`,
`media_css`) built from `PageDesignBlock`. Each `ThemedBlock` reads only its
own page-provided category channel, keeping defaults isolated; its own design
is not written back for nested blocks. Page templates render
`{% daisyui_theme_full_css daisyui_theme %}` in `<head>`, apply
`daisyui_page_background_css` to the body, and put
`{% daisyui_main_attrs daisyui_theme %}` on `<main id="main-content">`; body
blocks must be rendered with `{% include_block %}` (as `home_page.html` does) so
they receive the page context.

## Menus

`DaisyUIMenu` is a `ClusterableModel` snippet with revisions and preview. It
stores `branding`, `item_design`, and `body`, and is rendered by the
`daisyui_menu` inclusion tag. `menu_block.html` clears the page category design
channels before rendering, so page defaults do not leak into menu items or
branding. See [menus.md](menus.md).

## Errors

`errors/models.py` defines the status-specific `ErrorPage` snippet and
`errors/view_sets.py` registers **Errors → Error pages** in the Wagtail admin.
`errors/handlers.py` selects the active page, resolves its explicit or default
theme, and renders `templates/wagtail_daisIE/errors/error_page.html` with the
original HTTP status. Projects opt in from their root URL configuration, while
audience-gated pages can render the 403 snippet directly. See
[error-pages.md](error-pages.md).

## Icons

Provider-based registry; see [icons.md](icons.md).

## Invariants

See `AGENTS.md`. The most important are: no database queries at import time, and
nesting a `StreamBlock` inside a `StructBlock` by using the block instance
(never `StreamField`, which is a model field).

## Tests

`tests/` runs against `wagtail_daisIE.test.settings` (package only). Tests that
need the demo `home`/`blog` apps live in `demo/`.


## Feed and context decisions

- **Page-based feeds.** Public feed navigation uses `?page=N`. The initial render
  and every append request go through `Paginator`/`Page`.
- **Countless pagination (P2 pattern).** `CountlessPaginator` fetches
  `page_size + 1` rows and derives `has_next` from the extra row. It never calls
  `count()` or `num_pages`, so the default feed performs no count query.
- **Append-only Load More.** Load More requests the next page, appends only new
  items to the items container, and updates previous/next controls
  out-of-band. A real previous link remains in the DOM for no-JavaScript use.
- **Zero-XHR saved bindings.** Saved context bindings render their selected
  instance server-side; the editor does not make a background request to
  resolve an existing binding.
- **Bounded discovery.** Context-model `search_fields` bound admin search, and
  each feed filter can set `choice_limit` (default 100; autocomplete default 20,
  capped by `WAGTAIL_DAISIE_FEED_MAX_LIMIT`). Selected values are always kept.
- **django-filter adoption.** Standard feed filtering is parsed and validated
  through cached, dynamically built `FilterSet` classes. Custom `query`
  callables remain available. `resolve_order()` is still the only sort path.
- **iommi assessed, not adopted.** Its table/query/ordering stack would
  duplicate the package's DaisyUI/Wagtail rendering layer and move feed
  rendering into a parallel UI framework.
- **django-listing assessed and rejected.** Its licence terms and table-centric
  design did not fit a reusable Wagtail package.
