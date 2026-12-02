# Emails (MJML)

`EmailTemplate` lets authors build an email from the same design primitives
used for pages, and renders it to [MJML](https://documentation.mjml.io) which is
compiled to responsive HTML.

## Layout

Email now lives in the `wagtail_daisIE.notifications` app (installed via the
`[notifications]` extra), alongside audiences and campaigns:

```
src/wagtail_daisIE/notifications/
├── mjml.py            # component registry: attribute maps and backgrounds
├── email_rendering.py # theme/category defaults + two-pass MJML rendering
├── models.py          # EmailTemplate
├── view_sets.py       # Wagtail admin snippet group
└── email_blocks/      # email block subclasses (base, leaves, layout, content)
```

## How MJML is produced

1. `EmailTemplate.get_mjml()` calls `email_rendering.render_mjml`.
2. Pass one renders `emails/blocks/body_body.html` (`{% include_block content %}`).
   Every themed block resolves its `design` value through
   `base_blocks.mjml.build_design_style`, which returns literal CSS
   declarations (colours resolved from the active theme, because email clients
   do not support CSS custom properties). The declarations are split against the
   target component's attribute map (`notifications.mjml.ATTR_MAPS`):
   - accepted attributes become inline MJML attributes,
   - everything else (shadow, margin, …) becomes a `.daisie-<hash>` rule in the
     shared style registry.
3. Pass two renders `emails/blocks/body.html`, which emits `<mj-head>` and
   `<mj-body>` using the collected styles. The admin preview wraps the result in
   `{% mjml %}…{% endmjml %}` to compile it.

The two passes exist because `<mj-style>` can only live in `<mj-head>`, which is
rendered before the body that defines the styles.

## Defaults via `mj-attributes`

`<mj-head><mj-attributes>` carries:

- theme defaults: `mj-all` font family, `mj-text` colour/size/line-height,
  `mj-button` colours and radius (`EmailTemplate.get_theme()`, falling back to
  the default theme);
- the template's **per-category defaults** from `EmailTemplate.design`
  (a `PageDesignBlock`) as named `mj-class` entries:
  `daisie-container` (`mj-section`), `daisie-text` (`mj-text`),
  `daisie-button` (`mj-button`), `daisie-media` (`mj-image`).

Each block adds `mj-class="daisie-<category>"` only when its component matches
the category's canonical component, so section-only attributes never bleed into
e.g. an `mj-accordion`. Per-block design is emitted inline and wins over the
class, per MJML's precedence (inline > `mj-class` > component defaults >
`mj-all` > MJML defaults).

## Structure and attributes

The body-level editor palette (`EMAIL_BODY_BLOCKS`) offers **Section**,
**Wrapper**, **Hero**, **Raw HTML** and **Reusable content**. A section
defaults to a single implicit `mj-column`, but explicit **Column** and
**Group** blocks are available for multi-column layouts. The column palette
(`EMAIL_COLUMN_BLOCKS`) lists the leaf components. These two lists are the
source of truth for valid nesting; there is no runtime hierarchy table.

`notifications/mjml.py` keeps only the attribute model the renderer reads:

- `MJML_ATTRS` / `ATTR_MAPS` — the attributes each component accepts and the
  CSS-property to attribute mapping. Components whose colour attribute is
  `container-background-color` (e.g. `mj-accordion`, `mj-text`) are handled
  automatically.

Available column-level components: header, text, rich text, button, link, image,
divider, spacer, **accordion**, **carousel**, **navbar**, **social** and
**table**.

## Backgrounds

Backgrounds are mapped per component by
`notifications.mjml.build_background_attrs(value, tag, theme)`, which emits only the
attributes a component supports and **drops gradients** (no MJML component
supports them):

| Component(s) | Solid colour | Image |
|---|---|---|
| `mj-section`, `mj-wrapper` | `background-color` | `background-url`, `background-size`, `background-repeat`, `background-position` |
| `mj-hero` | `background-color` | `background-url`, `background-position`, `background-width`/`-height` (derived from the image) |
| `mj-column`, `mj-group`, `mj-button` | `background-color` | ✗ |
| `mj-text`, `mj-image`, `mj-divider`, `mj-spacer`, `mj-table`, `mj-carousel`, `mj-accordion`, `mj-social` | `container-background-color` | ✗ |
| `mj-accordion-*`, `mj-social-element` | `background-color` | ✗ |
| `mj-navbar`, `mj-navbar-link` | ✗ | ✗ |

The email design composites in `notifications/email_blocks/design.py` enforce this in the
editor: section/wrapper/hero use `BackgroundStreamBlock(allowed_types=("solid",
"image"))`, every other block uses `TextBackgroundBlock` (solid only), and the
navbar omits the background field. The hero image therefore comes from the
design background stream (`background-url`), not a separate field.

## Icons in email

Email clients cannot render inline SVG or `currentColor`, so the **Button**
block's icon is rendered as an inline data-URI `<img>` (`{% daisyui_email_icon %}`)
with explicit pixel dimensions and a resolved colour. The size follows the
button's `font-size` and the colour follows the button's text colour.

## Adding a component

1. Add the component’s attribute entry in `notifications/mjml.py` if it is not
   already covered.
2. Subclass the matching web block in `notifications/email_blocks/leaves.py`, set
   `email_mjml_tag` and `Meta.template` (a fresh `Meta`; Wagtail strips the
   inherited one) and add a template under
   `templates/wagtail_daisIE/emails/blocks/`.
3. Register it in `EMAIL_COLUMN_BLOCKS` (layout.py) or `EMAIL_BODY_BLOCKS`
   (content.py) as appropriate.

## Placeholders

Every email renders through a Django expression engine, so any content field
(subject, preheader, text, rich text, button/link labels, raw HTML) can contain
`{{ variable }}` expressions that are replaced with real values when the email
is sent or previewed.

Built-in variables:

| Variable | Example |
|----------|---------|
| `site` | `{{ site.hostname }}`, `{{ site.site_name }}`, `{{ site.root_url }}` |
| `now` | `{{ now|date:"j F Y" }}` (any Django `date`/`time` filter) |
| `recipient` / `user` | `{{ recipient.email }}`, `{{ recipient.first_name }}`, `{{ recipient.user.profile… }}` |
| `payload` | values from the bridge, campaign or integration, e.g. `{{ payload.code }}` |

Practical rules:

* Only `{{ ... }}` expressions are supported. Django template tags
  (`{% ... %}`) are shown literally.
* Substituted values are HTML-escaped.
* Values resolve from the same context as the rest of the site, so configured
  [context models](context-models.md) are available in emails too
  (`{{ meeting.title }}`).

The **help panel** on the Email template editor lists the built-ins plus the
variables declared by every configured notification bridge and by the installed
allauth events, and links to Django's date filter reference.

## Previewing with real values

The Wagtail preview renders the email with sample data (`now`, the current site
and a sample payload), so you can see how placeholders resolve before sending.

Emails can also be rendered programmatically:

```python
rendered = template.render(payload={"name": "Ada"}, recipient="ada@example.com")
rendered.subject  # "Hello Ada"
rendered.html  # compiled HTML
rendered.text  # plain-text fallback
```

## Limits

MJML has no equivalent for `box-shadow`, margins, `gap`, hover/active button
states or Tailwind's responsive/layout utilities. Those are emitted as scoped
`mj-style` CSS where possible and otherwise dropped. The component set mirrors
the [MJML documentation](https://documentation.mjml.io); new components only
need a block, a template and a registration entry.
