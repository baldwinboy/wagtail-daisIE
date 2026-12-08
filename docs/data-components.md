# Data-driven components

Components let editors render project data and trigger actions without custom
templates: **Feeds** (filterable, AJAX-paginated lists), **Actions** and
**Calendars**. They use the context models declared in
`WAGTAIL_DAISIE_CONTEXT_MODELS` (see [context-models.md](context-models.md)) and
developer-defined actions.

Feeds, calendars and actions are content blocks, available in any page body.

The `Feed` snippet comes from the required `wagtail_daisIE.feeds` app; the Feed
and Calendar blocks live in `feeds/blocks_data.py`. Actions are code-only
(`dynamic/action_blocks.py`).

## Action buttons

Actions are named callables declared in settings:

```python
WAGTAIL_DAISIE_ACTIONS = {
    "basket.add": {
        "label": "Add to basket",
        "handler": "myapp.actions.add_to_basket",
    },
}
```

A handler is called as `handler(request, data)` where `data` is the POST data.
Return an `HttpResponse` (for example a redirect or JSON), or `None` to redirect
back to the referring page.

```python
# myapp/actions.py
from django.shortcuts import redirect


def add_to_basket(request, data):
    pk = data.get("target")
    basket = request.session.setdefault("basket", [])
    if pk and int(pk) not in basket:
        basket.append(int(pk))
    return redirect(request.META.get("HTTP_REFERER", "/"))
```

The **Action** block is a struct of:

- **Action** — a key from `WAGTAIL_DAISIE_ACTIONS`.
- **Target expression** — an optional expression resolved against the current
  item and sent as `target`, e.g. `{{ bread.pk }}`.
- **Button** — a normal button block (same appearance/design logic), with an
  extra **Make the parent card clickable** option.
- **Confirmation** — an optional DaisyUI **alert** (text, icon, colour, style,
  direction) added to Django messages when the action runs.

The button's pre-submit dialog and the action's post-submit alert are optional
one-item streams. With no item, no modal is rendered, no hidden message fields
are emitted, and no message is added.

Action buttons post with CSRF protection to the configured endpoint. Include the
Daisie URLs in your project:

```python
# urls.py
(path("daisie/", include("wagtail_daisIE.dynamic.urls")),)
```

The action `<form>` is a layout wrapper only: it ignores the surrounding card or
section design, while the button keeps its own design (and menu item defaults in
a menu). The button-only action is a plain form; the action view adds its
confirmation to Django messages and redirects back. See the htmx-enhanced
**Action form** below for data-collecting forms.

### Confirmation alerts

When an action's **Confirmation** is set, the action view adds its text (and
icon) to `django.contrib.messages` after the handler runs, so the message
survives the POST redirect. Render it as a DaisyUI alert in your base template:

```django
{% load wagtail_daisIE_tags %}
{% daisie_messages %}
```

Each message uses the alert colour/style/direction configured on the action
block via `message.extra_tags`; other messages fall back to `alert-<level>`.
The submitted values are treated as untrusted: text is escaped, the icon is
validated and only allowlisted alert classes are accepted.

### Clickable cards

Inside a **Card**, a button or action button can set **Make the parent card
clickable**. The control then renders as a bare `absolute! inset-0!` overlay
that covers the card (the card gets `relative overflow-hidden cursor-pointer`),
so the whole card is the click target while the rest of the content still
renders. Outside a card the option is ignored and the button renders normally.

### Confirmation dialog

A configured pre-submit dialog renders in both normal and clickable-card modes.
In clickable-card mode the card overlay opens the dialog instead of submitting;
confirming submits the action and cancelling closes the dialog without
submitting.

**Header** is a **Header** block and **Body** is an **Inline text** block, so
both support their own typography/design and audience settings. Existing
`title`/`text` values are adapted automatically.

**Dialog panel design** styles the modal panel, while **Confirm button** and
**Cancel button** appearance settings style the dialog actions. The dialog uses
`role="dialog"`, `aria-modal="true"`, a labelled header and a described body.

## Action forms

The **Action form** block collects inputs and posts them to a configured action
in a single `<form>`. Use it for "mini-forms" — settings panels, preference
toggles, short submissions — instead of building a whole form page.

It is a struct of:

- **Action** — a key from `WAGTAIL_DAISIE_ACTIONS`.
- **Target expression** — an optional expression sent as `target`.
- **Fields** — any of the action field types: input, textarea, select, checkbox,
  toggle, radio, range, rating, file and autocomplete. Each field's **Field
  name** becomes the key the handler reads from `data`. A Fieldset is not an
  action field type: declare its checkboxes as separate checkbox fields and
  arrange them with **Field list layout**.
- **Button** — the themed submit button.
- **Form design** — optional container design (padding, background, border,
  spacing) applied to the `<form>` element only. Fields keep their own design
  and fall back to the page's container defaults.
- **Field list layout** — arranges the wrapper around all fields: column, row,
  wrapping layouts, grid, gap, alignment, size, overflow and responsive overrides.
  The default is a full-width column.
- **Preset fields** — may include `field_layout`, and radio presets may include
  `group_layout` and `option_layout`. Preset checkboxes are declared as
  separate checkbox fields and arranged through **Field list layout**; no
  separate checkbox-group preset type is used.
- **Field wrapper layout** — treats each field's wrapper as a layout item:
  width, grow/shrink/basis, margin, order, align-self and grid spans. Grid spans
  apply when the field list is a grid.
- **After submit** — `Update in place` (default), `Reload the page`, or
  `Follow the response`.
- **Confirmation** — an optional DaisyUI alert shown after the action runs.

Action fields can also be declared in settings, so editors do not need to
recreate them:

```python
WAGTAIL_DAISIE_ACTIONS = {
    "profile.update": {
        "label": "Update profile",
        "handler": "myapp.actions.update_profile",
        "fields": [
            {
                "type": "input",
                "name": "display_name",
                "label": "Display name",
                "required": True,
            },
            {
                "type": "select",
                "name": "diet",
                "label": "Diet",
                "options": ["Omnivore", "Vegetarian"],
            },
            {
                "type": "checkbox",
                "name": "newsletter",
                "label": "Newsletter",
            },
        ],
    },
}
```

`fields` is optional, and declaration order is preserved. Every field needs
`type`, `name` and `label`; `required` is optional. Supported types and their
additional keys:

- `input` — `input_type`, `placeholder`, `value`, `helper_text`, `error_text`
- `textarea` — `placeholder`, `rows`, `helper_text`, `error_text`
- `select` — `options`, `placeholder`, `helper_text`, `error_text`
- `checkbox` / `toggle` — `checked`, `helper_text`
- `radio` — `options`
- `range` — `minimum`, `maximum`, `step`, `value`
- `rating` — `maximum`, `value`
- `file` — `accept`, `multiple`, `helper_text`
- `autocomplete` — `options` or `options_source`, `selected`, `value_field`,
  `label_field`, `placeholder`, `helper_text`, `error_text`

Malformed field presets are reported by the `wagtail_daisIE.E002` system check.

Configured presets render automatically in declaration order. An editor field
with the same **Field name** overrides the preset’s label, help text and
design; presets without an editor override still render. Fields are stacked
vertically and full width, with preset checkbox fields kept in separate
wrappers.

When an action declares fields, editor fields are overrides only: each one needs
a unique **Field name** that matches a configured field and the same block type.
The configured `name` and `type` are authoritative, and a declared `required`
value overrides the editor’s setting. Invalid overrides are rejected with an
admin validation message. With no configured fields, editor fields define the
form on their own, but each still needs a unique, non-empty name.

The form posts to the same action endpoint as the button action. On htmx
requests the endpoint returns a small alert fragment (the **After submit**
behaviour above); without JavaScript it is a normal `POST` that redirects back
with the confirmation in `{% daisie_messages %}`. Both paths use the same
configured values; an unconfigured confirmation produces no message or fragment.
The confirmation fields are treated as untrusted (escaped text, validated icon,
allowlisted alert classes).

Unlike `DaisieFormPage`, an **Action form** is not bound to a model and does not
create an instance automatically — the handler decides what to do with the
posted data (`request.POST` / `request.FILES`). A form containing a **File
input** automatically uses `multipart/form-data`, so uploads arrive in
`request.FILES`. It can be placed inside a **Tab** block so several independent
forms share one page; each form keeps its own status area.

## Feeds

A **Feed** is a reusable snippet (**Design → Feeds**) that renders instances of a
context model. Because it is server-side data, the endpoints needed for AJAX
filtering and infinite scroll can re-read the stored, admin-designed item
blocks.

Feed fields:

* **Title** — a friendly display name shown in the CMS and snippet chooser.
  Defaults to the internal name when blank.
* **Internal name** — a unique identifier used in templates and feed blocks;
  not shown to visitors. The admin fills it from the title as you type, until you
  edit it manually.
* **Model** — a key from `WAGTAIL_DAISIE_CONTEXT_MODELS`.
* **Order by**, **Items per page**, **Empty message**.
* **Infinite scroll** — load more on scroll; otherwise a **Load more** button.
* **Filters** — select and order the filters declared on the model (below).
* Each page is bounded by `WAGTAIL_DAISIE_FEED_MAX_LIMIT` (default `1000`, the
  page size cap) and the highest page start by `WAGTAIL_DAISIE_FEED_MAX_OFFSET`
  (default `1000000`). Raise these settings for feeds that legitimately need
  larger pages or deeper pagination.
* **Item design** — the blocks used for each item. This is the **same set as a
  page body** (sections, grids, cards, accordions, images, feedback, inputs,
  newsletter…) plus **Action** blocks, so items can use any Daisie block.
  Wrapping each item in a **Card** is the recommended pattern; a card may contain
  an action, and the action (or a plain button) can make the whole card
  clickable (see [Clickable cards](#clickable-cards)).

Because a container in an item design can itself hold a feed or calendar, a data
block that would re-enter its own design is blocked at render time and rejected
by the block's `clean()` validation. See
[block-palettes.md](block-palettes.md#runtime-data-recursion).

Inside the item blocks the instance is available under the model key, e.g.
`{{ bread.name }}`, `{{ bread.image }}` (with an image block in *From context*
mode), `{{ bread.url }}` and an action button with target `bread.pk`. Eager
loading (`select_related` / `prefetch_related`) and the model's `queryset` are
applied automatically.

#### Query budget

A feed render makes one page query plus one query for each configured
`select_related` or `prefetch_related` relation on the item's context model, and
one query for each many-to-many relation reached through a prefetch. The count
does **not** grow with the number of items on the page: rendering eight items
costs the same as rendering four. The test suite asserts these exact counts (not
upper bounds), so adding a per-item query fails the suite.

A **Feed block** in a page or menu references a Feed snippet.

### Showing the total count

The feed uses a countless paginator by default, so no total is computed and no
count query is made. `{{ total }}` is empty and `data-daisie-feed-total` is
absent unless the stock ``Paginator`` fallback is used (only when the countless
page subclass is rejected), in which case the total is computed with one count
query per request. The empty status element
`<div data-daisie-feed-status aria-live="polite"></div>` is kept for HTMX
accessibility and is left unpopulated by the package.

If a visible count is needed, the default paginator does not provide one. Use
one of these supported approaches:

* Override `wagtail_daisIE/blocks/data/feed_body.html` and compute the count in
  your own view/template tag.
* Add a dedicated project block or template tag that counts the same filtered
  queryset.
* The stock `Paginator` fallback exposes `total`, but it is only used when the
  countless page subclass is rejected and should not be relied on for normal
  rendering.

### Item visibility

Every feed item uses the feed's single **Item design**. Use block **Visibility**
settings to hide or show individual blocks per item, with a switch or a
model-context condition. Context conditions are evaluated against the current
feed item, so `user.username is exactly ada` applies per rendered item. See
[visibility.md](visibility.md).

Item variants and alternate item designs are no longer available.

### Layout

Each feed has a **Layout**: **Grid**, **Row** or **List**.

* **Grid** — responsive columns (1–6) using **Grid columns** and **Gap**.
* **Row** — **Row behaviour** chooses whether items **wrap onto new lines** or
  **scroll horizontally**.
* **List** — a divided, full-width list.

A **Feed block** can override the feed's layout per placement (**Layout
override**); leave a field blank to use the feed's value.

Admins can let visitors switch layout with **Let visitors switch layout** and
**Toggle options** (Grid/List, Grid/Row or Row/List). The toggle is a set of
radio inputs inside the filter form: changing one re-requests the feed with
`?layout=<value>` and the server renders the chosen layout. Without JavaScript
the radios are part of the `GET` form, so the layout is applied on submit.
When **Let visitors switch layout** is off, `?layout=` is ignored: the setting
is authoritative.

### Filtering

Feed filters are parsed and validated with django-filter (FilterSet). The package owns the filter definitions and UI; standard parameter parsing is upstream.


Filters are declared per context model (developers) and selected/ordered on the
Feed (admins):

```python
WAGTAIL_DAISIE_CONTEXT_MODELS = {
    "meeting": {
        "label": "Meeting",
        "model": "meetings.Meeting",
        "filters": {
            "language": {
                "label": "Language",
                "type": "choice",
                "field": "language",
                "choices": "myapp.filters.languages",  # (request, page) -> [{value,label}]
            },
            "topic": {
                "label": "Topic",
                "type": "choice",
                "multi": True,
                "field": "topics__slug",
                "choices": "myapp.filters.topics",
            },
            "starting": {
                "label": "Starts after",
                "type": "date_range",
                "field": "starts_at",
            },
            "price": {"label": "Price", "type": "number_range", "field": "price"},
            "available": {
                "label": "Available",
                "type": "boolean",
                "field": "is_available",
            },
            "text": {
                "label": "Search",
                "type": "search",
                "fields": ["title", "summary"],
            },
        },
    },
}
```

| Type | UI | Query |
|------|----|-------|
| `choice` (`multi: false`) | DaisyUI filter tabs (radio) | `field=value` |
| `choice` (`multi: true`) | checkbox buttons | `field__in=values` |
| `choice` (`multi: true`, `autocomplete: true`) | searchable multi-select (long option lists) | `field__in=values` |
| `boolean` | Yes/No tabs | `field=True/False` |
| `date` | date input | `field__date=…` |
| `date_range` | two date inputs | `field__date__gte/__lte` |
| `number_range` | two number inputs (price) | `field__gte`/`__lte` |
| `search` | text input | `field__icontains` (OR over `fields`) |
| `sort` | order `<select>` | `?filter_<key>=<order_by>` (only when the feed selects it) |

`choices` may be a callable `(request, page) -> [{"value","label"}]`, a list of
`(value, label)` pairs, or a dotted path to such a callable. Invalid values are
ignored.

Three extras cover the rest:

* **`autocomplete: true`** (on a `multi` choice filter) renders the searchable
  multi-select control instead of checkbox buttons — the same widget used by the
  `tags`/`languages` form-field types. It works with or without JavaScript.
  `type: "autocomplete"` is accepted as a shorthand for `type: "choice"` with
  `autocomplete: true`.
* **`choice_limit`** — caps how many choices are rendered for that filter.
  Defaults to `100` for choice filters and `20` for autocomplete filters, and
  is capped by `WAGTAIL_DAISIE_FEED_MAX_LIMIT`. Selected values outside the
  limit are always retained with their label. When an autocomplete filter has
  more choices than its limit, the control searches the remaining choices through
  the public `feed_filter_choices` endpoint instead of rendering every option.

* **`query`** — a callable `(queryset, params, key) -> queryset` (or dotted path)
  for filters that need annotations or custom lookups, e.g. “at capacity”
  (`queryset.annotate(...).filter(...)`). It takes precedence over `field`.
* **`sort`** — a `choice`-style filter whose option values are `order_by`
  expressions; the visitor's selection overrides the Feed's **Order by** when
  that filter is placed on the feed.

Filter declarations are validated by a system check (unknown types, missing
fields, invalid search fields, non-positive `choice_limit`, and unresolvable
`query` callables). An invalid declaration is skipped with a warning when the
filterset is built, so one bad filter never disables the others; invalid user
input skips only the affected filter.

Each selected filter can be styled individually, and the controls offered
depend on the filter type:

* **Button filters** (choice, multi-choice, boolean) expose **Filter buttons**
  (`ButtonAppearanceBlock`) — colour, style, size, behaviour and modifier for the
  normal, hover and active states. The **selected** tab uses the configured
  active state (with DaisyUI’s `btn-active` as a fallback).
* **Input filters** (date, date range, price range, search, sort, autocomplete)
  expose **Input design** (typography and input styling).
* All filters expose **Label design** (typography for the legend),
  **Container design** (the fieldset/wrapper) and **Menu item design** (extra
  styling when the feed uses a filter menu).
* **Collapsed** renders a filter inside a collapsible control.
* The Reset control on a single-choice or boolean filter clears only that
  filter group; other filters, search and layout are preserved.
* **Feed filter menu** can place the filters and the layout toggle inside a
  dropdown or modal, with its own trigger appearance, panel design and
  container design. **Include the layout toggle** controls whether the layout
  switch moves into the menu.

Date and date-range filters work with both `DateField` and `DateTimeField`
(datetimes are compared by date).

The Feed’s **Submit / Load more button** exposes the same button appearance,
styling the filter form’s Apply button and the Load more button.

### htmx and infinite scroll

Filtering, layout and pagination request the feed body fragment from
`wagtail_daisIE_dynamic:feed_items` and swap it in place with
[htmx](htmx.md), so the page does not reload. Filters fire a request on change
(and after a short typing delay for the search input). **Load more** requests the
next page with `?page=N` and appends only the new items to the items container,
while updating the next/previous controls out of band; the previous control is
hidden during this append but a real previous link remains in the DOM for
no-JavaScript. With **Infinite scroll** enabled the same request fires when the
button scrolls into view; otherwise a **Load more** button is shown.

The page URL is updated with the active filter and layout state so a copied or
refreshed URL restores the same feed. Pages containing more than one feed do not
synchronise the URL, to avoid one feed overwriting another. The per-placement
layout override and page context are carried internally on feed requests, not
in the visible URL.

Pagination uses `page` and the feed’s configured page size. `page_size` may
override the configured size for one request; it is clamped to the configured
maximum. `limit` and `offset` are ignored and removed when the URL is rewritten
after a filter change.

Every control is a real `GET` form field or link, so the feed still works
without JavaScript — the page reloads and the server renders the same state
(the block reads `?page=`/`?layout=` from the request).

### Example: a blog feed

The demo's blog index renders a feed bound to `blog_post` whose `queryset`
(`blog.feed.live_posts`) returns live posts scoped to the current index, with
`tag` (single) and `author` filters and a date-range filter. The item is a
**Card** containing a dynamic image, title, introduction and a **Button** whose
destination is `{{ blog_post.url }}` with **Make the parent card clickable** set,
so the whole card links to the post.

### Example: a cart-style basket

A feed bound to a session-derived context model acts as a cart (`bread`/`basket`
in the demo); its item cards include an **Add to basket** / **Remove** action,
with a separate **Clear basket** action on the page whose confirmation alert is
shown after the basket is emptied.

## Tag badge lists

The **Tag badge list** block turns a dynamic tags expression into badges:

- **Tags expression** — `{{ peer_profile.tags }}` or another manager/queryset
- **Maximum tags** — 1–20, default 5
- **Show “+N more”** — displays the remaining count
- **Empty text** — optional message when there are no tags
- badge colour, style and size

Empty managers/querysets render nothing and never leak a value such as
`peers.PeerProfile.None`. Use it in feed item cards or page bodies wherever a
record has tags.

## Calendar

The **Calendar** block renders a [Cally](https://cally.dev) date picker and, for
the selected day, that day's events as admin-designed cards (the same block set
as feed items).

* **Model**, **Date field**, **Event card**, **Initial date**, **Maximum
  events**, **Empty message**.

All events are rendered server-side (one hidden panel per day) and the bundled
script toggles the correct panel when the date changes — no per-click request.
Cally is loaded from a version-pinned URL you can override:

```python
WAGTAIL_DAISIE_CALLY_URL = "https://unpkg.com/cally@0.9.2"
```

## Autocomplete and attachments

The **File input** and **Autocomplete** are data-input blocks. Because the
top-level page palette is fixed — adding a block there changes every project's
frozen `StreamField` and forces migrations — the autocomplete is offered inside
the keyed nested streams: **Fieldset**, **Action form** fields and **Tab**
content. The **File input** is also a top-level data-input block.

To use them in a project's own `StreamField`, import the block set:

```python
from wagtail import blocks
from wagtail_daisIE.blocks import AUTOCOMPLETE_BLOCKS, INPUT_BLOCKS


class MyPage(Page):
    body = blocks.StreamField(
        [*INPUT_BLOCKS, *AUTOCOMPLETE_BLOCKS], use_json_field=True
    )
```

Every block is a compact (`DaisieStructBlock`) block, so it serialises by a
stable registry key; adding one to a project's own model is a project-owned
migration that keeps `block_lookup` small (see [migrations.md](migrations.md)).

The autocomplete's `daisyui_autocomplete.js` and the file input's
`file_input.js` are loaded by the block templates (and by the admin widgets
through their `Media`). Include `{% daisie_styles %}` in the base template as
usual.

For the same controls on **form pages** (file/image/attachment uploads and a
searchable multi-select), register form field types — the package ships no
defaults, so copy the demo's `WAGTAIL_DAISIE_FORM_FIELD_TYPES` and see
[forms.md](forms.md#file-and-image-uploads).

## The demo

`just demo` seeds a **Bread** model, a blog feed and pages that demonstrate these
components:

* **Blog feed** — tag/author filters and a date range, AJAX-paginated.
* **Breads and basket** — a breads feed with **Add to basket**, a basket feed
  with **Remove**, and a **Clear basket** action.
* **Bread calendar** — breads grouped by `added_on`, with an add-to basket
  action per event card.

See `demo/breads/actions.py`, `demo/blog/filters.py`, `demo/breads/models.py`
and `demo/base/management/commands/load_initial_data.py`.
