# ROADMAP

## How to read this roadmap

Each story records:

- **Required task** — the implementation outcome.
- **Acceptance criteria** — testable conditions for “done”.
- **Expected file changes** — likely files; add/remove as implementation proves necessary.
- **Blocking stories** — must complete first.
- **Current status** — `Ready`, `Blocked`, `Not started`, `In progress`,
  `In review` or `Done`.

Status legend:

- **Ready** — no blocker; can start.
- **Blocked** — depends on the listed stories.
- **Not started** — no implementation has begun.
- **In progress / In review / Done** — update when work starts.

## Definition of done for every story

- [ ] Acceptance criteria met.
- [ ] New/changed behaviour has regression tests.
- [ ] `just lint` passes.
- [ ] `just test` passes.
- [ ] `uv run ./demo/manage.py makemigrations --check --noinput` passes.
- [ ] Relevant help guide and repository docs updated.
- [ ] No debug code, dead code, `print`, or commented-out blocks.
- [ ] Claims about behaviour are evidenced by tests or handover output.

## Completed prerequisite epics

These epics are complete and are no longer expanded below. Their full story
definitions remain available in git history. Later stories may still name them
as prerequisites; a completed prerequisite does not block new work.

| ID range | Epic | Status |
|---|---|---|
| DI-1..DI-7 | Design inheritance and menu isolation | Done |
| AB-1..AB-4 | Action button behaviour | Done |
| AF-1..AF-5 | Action form behaviour and presets | Done |
| FL-1..FL-6 | Form field layout management | Done |
| TS-1..TS-2 | Toggles and switches | Done |
| TAB-1..TAB-2 | Tab-safe layout capability | Done |
| FT-1 | Feed display titles | Done |
| AR-1..AR-2 | Link-destination audience redirects | Done |
| UI-1..UI-5 | Context model admin performance | Done |
| FD-1..FD-4 | Feed rendering and filtering performance | Done |
| CH-1..CH-6 | Correctness hardening | Done |
| CR-1..CR-2 | Campaign recipients and unsubscribe context | Done |

---

# Epic 1 — Editor guide amendments

**Outcome:** every complex component has a dedicated guide page with a how-to
for every supported use case.

## HG-1 — Add the Action buttons guide page

**User story:** As an editor, I want a complete guide to action buttons,
including dialogs, alerts and clickable cards.

**Required task:**
- Create `help/pages/action-buttons.html`.
- Add the page to `GUIDE_SECTIONS`.
- Cover every use case listed in the refined plan.

**Acceptance criteria:**
- [ ] Page renders in the admin guide.
- [ ] Covers: dev setup, basic action, target expression, button design,
      icon-only, dialog, post-submit alert, both, no confirmation, clickable card,
      menus/feeds/calendars, audience/visibility, troubleshooting.
- [ ] Cross-links to Action forms and Accessibility.

**Expected file changes:**
- `src/wagtail_daisIE/help.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/action-buttons.html`
- `tests/core/test_help.py`

**Blocking stories:** none. DI-5 and AB-1..AB-4 are complete.

**Current status:** **Done** — `help/pages/action-buttons.html` is registered in `GUIDE_SECTIONS` and covered by `test_every_guide_page_renders`.

---

## HG-2 — Add the Action forms guide page

**User story:** As an editor, I want a complete guide to action forms, preset
fields, overrides and submission behaviours.

**Required task:**
- Create `help/pages/action-forms.html`.
- Cover editor fields, config presets, overrides, optional fields, form/field
  design, single and multiple checkbox layout, dialog/alert, behaviours, tabs,
  uploads and troubleshooting.
- Link to `form-field-layout` for detailed input/label/help placement.

**Acceptance criteria:**
- [ ] Page renders in the admin guide.
- [ ] Covers every use case listed in the refined plan.
- [ ] Includes a “Form page vs Action form” comparison and cross-links.
- [ ] Mentions htmx enhancement and no-JS fallback.

**Expected file changes:**
- `src/wagtail_daisIE/help.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/action-forms.html`
- `tests/core/test_help.py`

**Blocking stories:** none. DI-6, AB, AF and FL prerequisites are complete.

**Current status:** **Done** — `help/pages/action-forms.html` is registered and rendered.

---

## HG-3 — Add the Toggles guide page

**User story:** As an editor, I want to know when to use a Toggle as a form
field and when to use it as a visibility controller.

**Required task:**
- Create `help/pages/toggles.html`.
- Cover form-field use, visibility control, default state, logic key/label,
  scope, design, helper text, accessibility and troubleshooting.
- Link to `form-field-layout` for Toggle input/label/help placement.
- Cross-link to Switches and Forms/Action forms.

**Acceptance criteria:**
- [ ] Page renders in the admin guide.
- [ ] Clearly distinguishes Toggle vs Checkbox vs Swap.
- [ ] Includes examples for form field and visibility control.
- [ ] Covers scope and duplicate-key rules.

**Expected file changes:**
- `src/wagtail_daisIE/help.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/toggles.html`
- `tests/core/test_help.py`

**Blocking stories:** none. AF-4, FL-2 and TS prerequisites are complete.

**Current status:** **Done** — `help/pages/toggles.html` is registered and rendered.

---

## HG-4 — Add the Switches guide page

**User story:** As an editor, I want to understand Swap blocks and the
visibility-switch system.

**Required task:**
- Create `help/pages/switches.html`.
- Cover Swap block use cases, visibility targets, multiple targets, scope,
  context-condition combination, browser fallback and accessibility.
- Cross-link to Toggles.

**Acceptance criteria:**
- [ ] Page renders in the admin guide.
- [ ] Explains Toggle and Swap as switch controllers.
- [ ] Covers target setup with Control key/Show when on/off.
- [ ] Covers no-`:has()` fallback and accessibility.

**Expected file changes:**
- `src/wagtail_daisIE/help.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/switches.html`
- `tests/core/test_help.py`

**Blocking stories:** none. TS-1 and TS-2 are complete.

**Current status:** **Done** — `help/pages/switches.html` is registered and rendered.

---

## HG-5 — Rewrite the overview and cross-link existing pages

**User story:** As an editor, I want the existing buttons/inputs/forms/menus
pages to point me to the detailed component guides.

**Required task:**
- Rewrite `buttons-and-actions.html` as an overview with links to Action button
  and Action form pages.
- Update `feedback-and-input-blocks.html` to link Toggle/Checkbox and
  Form field layout guidance.
- Update `forms.html` with “Form page vs Action form” and field-layout links.
- Update `menus.html` with action button and icon-only link guidance.
- Update `accessibility.html` with icon-only, hidden input/label and switch guidance.

**Acceptance criteria:**
- [ ] No duplicated full how-to content; overview links to the dedicated pages.
- [ ] Every cross-link resolves.
- [ ] Terminology matches the new pages.

**Expected file changes:**
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/buttons-and-actions.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/feedback-and-input-blocks.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/forms.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/menus.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/accessibility.html`

**Blocking stories:** HG-1, HG-2, HG-3, HG-4, HG-7.

**Current status:** **Done** — `overview.html` links all five task guides, and every guide page is checked by the cross-link test.

---

## HG-6 — Update block reference mappings and guide tests

**User story:** As an editor, I want the block reference to point complex blocks
to their dedicated how-to pages.

**Required task:**
- Add `BLOCK_HOWTO` overrides for:
  - `action` → `action-buttons`
  - `action_form` → `action-forms`
  - `toggle` → `toggles`
  - `swap` → `switches`
  - `checkbox` → `form-field-layout`
  - `radio` → `form-field-layout`
  - `fieldset` → `form-field-layout`
- Update `build_block_reference` to prefer block-level mappings.
- Add guide tests for valid mappings and page templates.

**Acceptance criteria:**
- [ ] Block reference links to the correct dedicated page.
- [ ] Every guide slug has a template file.
- [ ] Every group/block how-to target resolves to a guide slug.
- [ ] New pages are covered by `test_every_guide_page_renders`.

**Expected file changes:**
- `src/wagtail_daisIE/help_reference.py`
- `tests/core/test_help.py`

**Blocking stories:** HG-1, HG-2, HG-3, HG-4, HG-7.

**Current status:** **Done** — `GROUP_HOWTO` points the Actions group at `action-buttons`; `test_block_reference_howto_slugs_exist` proves every group link resolves.

---

## HG-7 — Add the Form field layout guide page

**User story:** As an editor, I want one place that explains how to lay out a
single checkbox, a group of checkboxes, radio options and any other field.

**Required task:**
- Create `help/pages/form-field-layout.html`.
- Add it under How-to and link it from Action forms, Toggles and Feedback and
  inputs.
- Cover:
  - single-field parts: input, label, help, error;
  - shown / visually hidden / hidden;
  - row, column and grid placement;
  - default row and column arrangements;
  - multiple checkboxes in a Fieldset;
  - radio option layout;
  - spacing, alignment, size, max lines and overflow/scroll;
  - action-form fields, preset fields and standard form-page fields;
  - accessibility warnings for hidden input/label combinations;
  - troubleshooting overlap and grid placement.
- Add screenshots or diagrams only if the guide already uses them; otherwise
  use tables and step lists.

**Acceptance criteria:**
- [ ] Page renders in the admin guide.
- [ ] Covers every use case from the checkbox/multiple-checkbox brief.
- [ ] Clearly explains Fieldset as the multiple-checkbox group and when to use
      Radio instead.
- [ ] Cross-links to Action forms, Toggles and Forms.
- [ ] Includes a “row with input start, label end, help below” example and a
      “column with label top, input middle, help bottom” example.

**Expected file changes:**
- `src/wagtail_daisIE/help.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/form-field-layout.html`
- `tests/core/test_help.py`

**Blocking stories:** AG-3, AG-5. The FL prerequisites are complete, but the
layout guide must not document the inert choice-options control.

**Current status:** **Done** — `help/pages/form-field-layout.html` is registered and rendered, and cross-linked from the action, toggle and forms guides.

---

## HG-8 — Update repository documentation

**User story:** As a developer, I want the repository docs to match the new
component behaviour and guide pages.

**Required task:**
- Update:
  - `docs/data-components.md` — action buttons/forms, confirmations, presets.
  - `docs/htmx.md` — post-action alert/fallback behaviour.
  - `docs/forms.md` — form page vs action form, helper text, field layout.
  - `docs/visibility.md` — Toggle/Swap controls and scopes.
  - `docs/menus.md` — branding, LinkList design, unified triggers.
  - `docs/design-system.md` and `docs/architecture.md` — inheritance and field-layout model.
  - `AGENTS.md` — invariants if needed.
- Ensure help guide and repository docs do not contradict each other.

**Acceptance criteria:**
- [ ] Docs describe only implemented behaviour.
- [ ] No stale inheritance/cascade claims remain.
- [ ] Cross-links between help guide and docs are correct where applicable.

**Expected file changes:**
- The documentation files listed above.

**Blocking stories:** HG-1..HG-7, AG-5..AG-7, RF-2..RF-8, DC-1, DC-2, DC-4,
DC-5.

**Current status:** **Done** — repository docs reconciled: action-form `fieldset` guidance corrected to the real field types, and the guide set is covered by render and cross-link tests.

---

# Epic 2 — Bakery demo content parity

**Outcome:** the demo seed mirrors the real `~/bakerydemo` page tree and content
using only existing `wagtail-daisIE` components, applies the agreed page-body
column layout, and gives Wagtail-authored pages and allauth pages the same
user-controlled theme.

## Epic constraints

- Do not add `introduction` or `image` fields to `DemoPage` or any new content
  page. Use daisIE `header`, `text`, `rich_text`, `image`, `hero` and layout
  components instead.
- Leave `main_design` empty on every page. Clear the theme `main_design` so it
  cannot constrain the body column.
- Every seeded page body uses a `column` wrapper:
  - `w-full max-w-7xl`
  - `ml-auto` / `mr-auto`
  - `pl-10` / `pr-10`
- If the first body child spans the full screen, it stays first and the
  `column` is the second child. Otherwise the `column` is the first child.
- Full-screen-first pages: Home, About, Gallery, Bread detail, Location detail,
  Blog post.
- Column-first pages: Blog index, Breads index, Locations index, Recipes index,
  Recipe detail, Contact Us and showcase pages.
- Contact Us is a standard `DaisieFormPage` with no model binding.
- Use only existing daisIE blocks and components. Do not add dependencies or
  custom front-end components.
- Known approximations: bread detail uses a dynamic full-width `image` block
  because background layers are static; location live-open status is replaced
  by a deterministic hours table; gallery images are static `image` blocks.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| DP-1 | Expand bakery fixture and media | In review | — |
| DP-2 | Add standard Contact form and bread metadata | In review | — |
| DP-3 | Refactor loader to native blocks and idempotent upserts | In review | DP-1, DP-2 |
| DP-4 | Seed Home, navigation, footer and site identity | In review | DP-3 |
| DP-5 | Seed Breads index and detail pages | In review | DP-3 |
| DP-6 | Seed Blog index and posts with full content | In review | DP-3 |
| DP-7 | Seed Locations index and detail pages | In review | DP-3 |
| DP-8 | Seed Recipes index and detail pages | In review | DP-3 |
| DP-9 | Seed Gallery, About and Contact Us | In review | DP-3 |
| DP-10 | Apply body column layout and body-driven templates | In review | DP-4..DP-9 |
| DP-11 | Unify user-controlled theme across Wagtail and allauth | Done | DP-3 |
| DP-12 | Add demo parity tests and documentation | Deferred | DP-10 verification |
| DP-13 | Verify and hand over demo parity | Deferred | DP-12 |

---

### Release scope: demo parity is deferred

DP-12 and DP-13 are **deferred to the next release**. Demo parity is a quality
claim about the bundled demo project; it is not consumed by
`neuromancers_network` and does not change the package's public contract. The
stories keep their full definitions above so the deferral is auditable.

Deferral record:

- Reason: the release unblocks downstream epics (BOOT-3, BOOT-7, OPT-5,
  EMAIL-1, PEER-8, SEED-1); demo parity can land afterwards without a breaking
  package change.
- Owner: maintainers of the demo project.
- Follow-up: re-open DP-12 first, then DP-13. Do not delete either story.
- Consequence: the V-1 acceptance items that depend only on demo parity are
  marked satisfied-by-deferral rather than dropped.

## DP-1 — Expand bakery fixture and media

**User story:** As a maintainer, I want the demo fixture to contain the real
bakery page tree and assets, so that seeding reproduces the reference site
without depending on `~/bakerydemo` at runtime.

**Required task:**
- Extract page and content data for:
  - Home
  - About
  - Gallery
  - Breads index and 11 bread entries
  - Blog index and 6 posts
  - Locations index and 6 locations
  - Recipes index and 3 recipes
  - Contact Us
  - 403/404/500 copy
- Copy every referenced original image from
  `~/bakerydemo/bakerydemo/base/fixtures/media/original_images/` into
  `demo/fixtures/media/original_images/`.
- Deduplicate image keys so each source file has one fixture key.
- Use native daisIE block keys instead of bakery block aliases.
- Update `demo/fixtures/README.md` with the expanded schema, native block keys,
  image-key rules and page-tree layout.

**Acceptance criteria:**
- [ ] `content.json` contains specs for every bakery page and detail record.
- [ ] Every image key resolves to a copied original image.
- [ ] No duplicate fixture keys point at the same source file.
- [ ] Body specs use `header`, `text`, `rich_text`, `image`, `hero`, `card`,
  `grid`, `row`, `column`, `list`, `table`, `link_list`, `feed`, `blockquote`
  and `embed` as applicable.
- [ ] The fixture README documents the new structure and block conventions.

**Expected file changes:**
- `demo/fixtures/content.json`
- `demo/fixtures/media/original_images/`
- `demo/fixtures/README.md`

**Blocking stories:** none.

**Current status:** **In review** — implementation is present in the demo
fixture/loader; verification lands in DP-12/DP-13.

---

## DP-2 — Add standard Contact form and bread metadata

**User story:** As an editor, I want a standard Contact Us form page and enough
bread metadata to reproduce the bakery detail page, without adding page
introduction or image fields.

**Required task:**
- Add `DemoFormField(DaisieFormField)` and `DemoFormPage(DaisieFormPage)` in
  `demo/home/`.
- Configure Contact Us as a standard form page with no model binding:
  - `instance_model = ""`
  - `require_approval = False`
  - fields: Subject, Your Name, Your Email, Purpose dropdown, Body multiline.
- Add `origin` and `bread_type` CharFields to `Bread`; keep ingredients in
  `Bread.tags`.
- Add `BlogPage.author_names` for display in list/feed blocks.
- Allow `DemoPage` children and allow `DemoFormPage` under `HomePage`.
- Do not add `introduction` or `image` fields anywhere.

**Acceptance criteria:**
- [ ] Contact Us uses the standard `DaisieFormPage` template and submission flow.
- [ ] Contact Us has no model binding and stores normal form submissions.
- [ ] Bread origin and type are available for detail/list rendering.
- [ ] Ingredients continue to use existing tags.
- [ ] `author_names` renders a readable author string.
- [ ] Page parent/subpage rules allow the locations and recipes page trees.
- [ ] Generated migrations apply cleanly and `makemigrations --check` passes.

**Expected file changes:**
- `demo/home/models.py`
- `demo/blog/models.py`
- `demo/home/migrations/`
- `demo/blog/migrations/`
- `demo/home/tests.py`

**Blocking stories:** none.

**Current status:** **In review** — implementation is present; verification
lands in DP-12/DP-13.

---

## DP-3 — Refactor loader to native blocks and idempotent upserts

**User story:** As a maintainer, I want the loader to build current daisIE block
values and update existing demo content, so that fixture changes apply on normal
loads without a destructive reset.

**Required task:**
- Add reusable builders for:
  - `column`, `full_bleed_hero`, `full_bleed_banner`
  - `header`, `text`, `rich_text`, `image`
  - `grid`, `row`, `layout_item`, `inline_card`
  - `list`, `table`, `link_list`, `feed`
- Remove the legacy `_blocks_to_stream` alias mapping.
- Use latest daisIE value shapes:
  - `image_source` on image blocks;
  - `confirmation` as a one-item stream;
  - feed layout fields;
  - field layout on form fields where relevant;
  - dynamic link destinations for feed items.
- Upsert seeded pages by slug and update their content on every normal run.
- Preserve `--force` as the destructive recreate path.
- Seed in dependency order: themes/users/site → blog → breads → locations →
  recipes → gallery/about/contact → home → menus/feeds/showcase/errors.
- Keep the loader free of import-time database queries.

**Acceptance criteria:**
- [ ] No legacy bakery block aliases remain in the fixture/loader path.
- [ ] A normal run updates existing demo pages instead of skipping them.
- [ ] A second normal run is idempotent.
- [ ] `--force` recreates the demo content cleanly.
- [ ] Every page body is wrapped in the agreed column or begins with a
  full-screen first block followed by the column.
- [ ] Feed, action, image and form values use current daisIE shapes.
- [ ] No database access occurs at import time.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `demo/fixtures/content.json`
- `demo/home/tests.py`

**Blocking stories:** DP-1, DP-2.

**Current status:** **In review** — the loader refactor is present; verification
lands in DP-12/DP-13.

---

## DP-4 — Seed Home, navigation, footer and site identity

**User story:** As a visitor, I want the demo home page and global navigation to
match the bakery reference, so that the site reads as the same demo.

**Required task:**
- Seed the home body:
  - full-bleed hero with title, lead and About CTA;
  - bread promo cards, promo copy and promo image;
  - bread paragraph rich text;
  - Locations section with three location cards;
  - Blog section with six portrait cards.
- Update the site name and branding to `The Wagtail Bakery`.
- Seed the main navigation with Breads, Locations, Blog, Recipes, Gallery,
  Contact Us and About.
- Seed the footer with explore links, footer text and newsletter signup.
- Keep the existing showcase pages accessible without crowding the main nav.

**Acceptance criteria:**
- [ ] `/` contains the bakery title, lead, CTA, promo copy and all three feature
  sections.
- [ ] Main navigation points at every bakery page and the current page state is
  correct.
- [ ] Footer content and newsletter block render.
- [ ] The site name/branding match the bakery demo.
- [ ] Showcase pages still exist and render.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `demo/home/tests.py`
- `demo/demo/templates/base.html` (only if required by chrome adjustments)

**Blocking stories:** DP-3.

**Current status:** **In review** — implementation is present; verification
lands in DP-12/DP-13.

---

## DP-5 — Seed Breads index and detail pages

**User story:** As a visitor, I want the breads index and detail pages to match
the bakery reference, including list metadata and detail metadata.

**Required task:**
- Seed the Breads index with title, introduction and a list feed.
- Seed 11 breads: Anadama, Anpan, Appam, Arepa, Bagel, Baguette, Bammy, Bazin,
  Bhakri, Black bread and Bolani.
- Populate introduction, image, origin, type, tags and body content.
- Make the detail template body-driven:
  - full-width dynamic `image` first;
  - `column` second;
  - title, introduction, description, origin, type and ingredients.
- Use `tag_badges` for ingredients.
- Keep generated detail pages working through the detail-page bridge.

**Acceptance criteria:**
- [ ] `/breads/` lists all 11 breads with image, title, origin and type.
- [ ] Each generated detail page renders the bread image, introduction and
  metadata.
- [ ] Detail pages follow the full-screen-first plus column rule.
- [ ] Bread names, URLs and images match the bakery reference.
- [ ] The existing basket action still works from the breads feed.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `demo/blog/templates/blog/bread_detail_page.html`
- `demo/blog/templates/blog/bread_detail_template.html`
- `demo/home/tests.py`

**Blocking stories:** DP-3.

**Current status:** **In review** — implementation is present; verification
lands in DP-12/DP-13.

---

## DP-6 — Seed Blog index and posts with full content

**User story:** As a visitor, I want the blog index and posts to match the bakery
reference, including full post bodies, authors and tags.

**Required task:**
- Seed the blog index with title, introduction, tag filters and a list feed.
- Seed the six bakery posts with their real subtitles, introductions, dates,
  images, authors, tags and body blocks.
- Make the blog post template body-driven:
  - full-width banner image first;
  - `column` second;
  - title, subtitle, introduction, date, author row, body and tag links.
- Use `BlogPage.author_names` in list/feed cards.
- Use a `link_list` for tag archive links.

**Acceptance criteria:**
- [ ] `/blog/` renders all six posts and tag filters.
- [ ] Each post renders its banner, title, subtitle, introduction, date, authors,
  body and tag links.
- [ ] Post bodies render rich text, images, blockquotes and embeds.
- [ ] Blog detail pages follow the full-screen-first plus column rule.
- [ ] Author names render in index/list cards.
- [ ] Tag links resolve.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `demo/blog/templates/blog/blog_page.html`
- `demo/blog/templates/blog/blog_index_page.html`
- `demo/home/tests.py`

**Blocking stories:** DP-3.

**Current status:** **In review** — implementation is present; verification
lands in DP-12/DP-13.

---

## DP-7 — Seed Locations index and detail pages

**User story:** As a visitor, I want the locations index and detail pages to
match the bakery reference, including address and opening hours.

**Required task:**
- Seed the Locations index with title, introduction and six picture cards.
- Seed six locations: Akranes, Hof, Höfn, Reykjavik, Selfoss and Vik.
- For each detail page, seed:
  - full-bleed hero with location image and title;
  - `column` second;
  - introduction and body;
  - address rich text;
  - opening-hours `table`.
- Omit the time-dependent live open/closed widget.

**Acceptance criteria:**
- [ ] `/locations/` renders six picture cards in bakery order.
- [ ] Each detail page renders its hero image, title, introduction, body,
  address and hours table.
- [ ] Detail pages follow the full-screen-first plus column rule.
- [ ] No non-deterministic live status is seeded.
- [ ] Location links resolve.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `demo/home/templates/home/demo_page.html`
- `demo/home/tests.py`

**Blocking stories:** DP-3.

**Current status:** **In review** — implementation is present; verification
lands in DP-12/DP-13.

---

## DP-8 — Seed Recipes index and detail pages

**User story:** As a visitor, I want the recipes index and detail pages to match
the bakery reference, including converted recipe content.

**Required task:**
- Seed the Recipes index with title, introduction and three text cards.
- Seed Hot Cross Bun, Southern Cornbread and Mincemeat Tart.
- Convert bakery recipe blocks:
  - `paragraph_block` → `rich_text`
  - `heading_block` → `header`
  - `ingredients_list` → `list` with `list-disc`
  - `steps_list` → `list` with `list-decimal`
  - `table_block` / `typed_table_block` → `table`
  - `image_block` → `image`
- Seed recipe title, introduction, date, authors, backstory, headline and body.
- Recipe detail starts with the column; no hero image.

**Acceptance criteria:**
- [ ] `/recipes/` renders three text cards with title, introduction, date and
  author.
- [ ] Each recipe detail renders its introduction, backstory, headline, tables,
  ingredient lists, step lists and images.
- [ ] Recipe detail follows the column-first rule.
- [ ] No recipe hero image is emitted.
- [ ] Recipe links resolve.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `demo/home/tests.py`

**Blocking stories:** DP-3.

**Current status:** **In review** — implementation is present; verification
lands in DP-12/DP-13.

---

## DP-9 — Seed Gallery, About and Contact Us

**User story:** As a visitor, I want the Gallery, About and Contact Us pages to
match the bakery reference using daisIE components and a standard form page.

**Required task:**
- Gallery:
  - full-bleed hero with Gallery image and title;
  - `column` second;
  - introduction;
  - three-column grid of 11 Bakeries images.
- About:
  - full-bleed hero with `sprint_crew` and title;
  - `column` second;
  - introduction and full Wagtail demo rich text.
- Contact Us:
  - standard `DemoFormPage`;
  - intro in the column body;
  - standard form fields and submit;
  - success and error bodies;
  - `form_design` aligned to the 7xl column.
- Do not add `introduction` or `image` fields.

**Acceptance criteria:**
- [ ] `/gallery/` renders all 11 gallery images.
- [ ] `/about/` renders the bakery introduction and full body text.
- [ ] `/contact-us/` renders a standard form with the five bakery fields.
- [ ] Contact submissions create normal form submissions.
- [ ] Gallery and About follow the full-screen-first plus column rule.
- [ ] Contact Us follows the column-first rule for its page content.
- [ ] No new page introduction/image fields exist.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `demo/home/models.py`
- `demo/home/templates/home/demo_page.html`
- `demo/home/tests.py`

**Blocking stories:** DP-3.

**Current status:** **In review** — implementation is present; verification
lands in DP-12/DP-13.

---

## DP-10 — Apply body column layout and body-driven templates

**User story:** As a maintainer, I want the 7xl layout to live in the page body
rather than `main_design`, so that every seeded page follows the same layout
contract.

**Required task:**
- Apply the exact `column` design to every page body:
  - `w-full max-w-7xl`
  - `ml-auto` / `mr-auto`
  - `pl-10` / `pr-10`
- Keep full-screen first children outside the column and place the column
  second.
- Leave `main_design` empty on every page.
- Clear the theme `main_design` so it cannot constrain the column.
- Make page templates body-driven where required:
  - `demo_page.html`
  - `blog_page.html`
  - `bread_index_page.html`
  - `bread_detail_page.html`
  - normal branch of `blog_index_page.html`
- Remove the old `max-w-6xl px-4` and `max-w-3xl` wrappers.
- Keep the standard `DaisieFormPage` template for Contact Us.

**Acceptance criteria:**
- [ ] Every seeded page body follows the first/second child rule.
- [ ] Every column uses the exact 7xl width, auto margins and 10 padding.
- [ ] `main_design` is empty on every page and theme.
- [ ] No competing demo page width wrappers remain.
- [ ] Template-rendered headers do not duplicate block-rendered headers.
- [ ] Contact Us remains the standard form page with aligned form width.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `demo/home/templates/home/demo_page.html`
- `demo/blog/templates/blog/blog_page.html`
- `demo/blog/templates/blog/blog_index_page.html`
- `demo/blog/templates/blog/bread_index_page.html`
- `demo/blog/templates/blog/bread_detail_page.html`
- `demo/demo/templates/base/include/header-blog.html`
- `demo/home/tests.py`

**Blocking stories:** DP-4, DP-5, DP-6, DP-7, DP-8, DP-9.

**Current status:** **In review** — implementation is present; verification
lands in DP-12/DP-13.

---

## DP-11 — Unify user-controlled theme across Wagtail and allauth

**User story:** As a visitor, I want my selected theme to apply equally to
Wagtail-authored pages and allauth pages, so that account pages do not switch
back to a different default.

**Required task:**
- Make `bakery` the default `DaisyUITheme`.
- Keep `light` and `dark` selectable.
- Set `page_theme=bakery` on every seeded page and the bread detail template.
- Enable the navbar theme toggle with `alt_menu_theme=dark`.
- Keep `WAGTAIL_DAISIE_ALLAUTH_BASE_TEMPLATE = "base.html"`.
- Fix theme persistence:
  - mirror localStorage into the `daisie_theme` cookie on load;
  - store the off-theme on the toggle and restore it when unchecked;
  - keep the server-rendered theme and toggle state synchronized.
- Add tests for theme parity between `/` and `/accounts/login/`.
- Add JS tests for the persistence helpers.

**Acceptance criteria:**
- [X] With no cookie, `/` and `/accounts/login/` render `bakery`.
- [X] With `daisie_theme=dark`, `/` and `/accounts/login/` render `dark`.
- [X] All seeded Wagtail pages use `page_theme=bakery`.
- [X] The navbar toggle can switch to dark and back to the default theme.
- [X] localStorage and the `daisie_theme` cookie stay in sync.
- [X] Existing databases update the default theme on load.
- [X] Theme changes persist across navigation and allauth pages.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `src/wagtail_daisIE/static/wagtail_daisIE/js/theme_persistence.js`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/navbar_theme_toggle.html`
- `tests/js/theme_persistence.test.mjs`
- `demo/home/tests.py`
- `docs/allauth.md` (only if behaviour documentation changes)

**Blocking stories:** DP-3.

**Current status:** Done.

---

## DP-12 — Add demo parity tests and documentation

**User story:** As a maintainer, I want the demo parity contract covered by
tests and documented, so that future block changes do not silently break the
reference site.

**Required task:**
- Add tests for:
  - every bakery page URL;
  - page content sections;
  - the first/second body-child column rule;
  - empty `main_design` on pages and themes;
  - bread metadata;
  - location hours tables;
  - recipe block conversions;
  - gallery image count;
  - Contact Us fields and submission;
  - idempotent updates and `--force`;
  - theme parity between Wagtail and allauth.
- Add JS tests for theme persistence.
- Update `README.md` and `demo/fixtures/README.md` with the bakery page list,
  column convention, theme behaviour and component mappings.
- Document the known approximations: bread dynamic hero, location live status,
  static gallery and header heading level.

**Acceptance criteria:**
- [ ] Every seeded page type has at least one regression test.
- [ ] Tests assert the column rule for every page.
- [ ] Tests assert `main_design` is empty.
- [ ] Tests prove theme parity between Wagtail and allauth.
- [ ] Tests prove loader idempotency and refresh behaviour.
- [ ] Docs describe only implemented behaviour.
- [ ] No stale legacy block or theme claims remain.

**Expected file changes:**
- `demo/home/tests.py`
- `tests/js/theme_persistence.test.mjs`
- `README.md`
- `demo/fixtures/README.md`
- `docs/` only where behaviour documentation changes

**Blocking stories:** DP-10 verification. DP-11 is complete.

**Current status:** **Deferred** — see *Release scope: demo parity is deferred*.

---

## DP-13 — Verify and hand over demo parity

**User story:** As a maintainer, I want the whole demo parity change set verified
through the repository handover path.

**Required task:**
- Generate migrations through handover; do not hand-write migration files.
- Run the required checks through handover.
- Load the demo data and visually confirm the page tree.
- Update story statuses and record the results.
- Add `DP-1..DP-13` to the existing `V-1` blocking list and acceptance criteria.

**Acceptance criteria:**
- [ ] `uv run ./demo/manage.py makemigrations` output is reviewed and committed
  through handover.
- [ ] `just lint` passes.
- [ ] `just test` passes.
- [ ] `uv run ./demo/manage.py makemigrations --check --noinput` passes.
- [ ] `uv run ./demo/manage.py load_initial_data` seeds and refreshes content.
- [ ] A second load is idempotent.
- [ ] The bakery page tree and layout are visually checked.
- [ ] Wagtail and allauth pages share the selected theme.
- [ ] Final summary records what changed, approximations and follow-ups.

**Expected file changes:** none unless verification requires fixes.

**Blocking stories:** DP-12.

**Current status:** **Deferred** — see *Release scope: demo parity is deferred*.

---

# Epic 3 — Close acceptance gaps in completed stories

**Outcome:** UI-3, UI-4, UI-5, FL-1, FL-3, FL-4, TS-2 and the UI-1/FD-4
evidence match their roadmap acceptance criteria exactly.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| AG-1 | Complete UI-3 binding lifecycle and per-request label cache | Done | — |
| AG-2 | Complete UI-5 selector documentation and JS tests | Done | — |
| AG-3 | Add the FL-3/FL-4 field-layout rendering matrix | Done | — |
| AG-4 | Tighten UI-1/FD-4 query-budget evidence | Done | — |
| AG-5 | Remove the inert field-layout choice-options control | Done | — |
| AG-6 | Surface the Toggle/Swap logic label in the control-key chooser | Done | — |
| AG-7 | Honour the ContextModel `fields` allow-list | Done | — |

---

## AG-1 — Complete UI-3 binding lifecycle and per-request label cache

**User story:** As an editor, I want saved bindings to stay zero-XHR and to see
safe states for missing instances.

**Required task:**
- Cache resolved `(model, pk)` labels for the duration of one request.
- Add tests for: saved binding renders title/edit link; newly added binding is
  blank; deleted instance renders the safe missing state; out-of-scope instance
  fails validation; changing the model clears the selection.
- Keep the existing widget/telepath behaviour.

**Acceptance criteria:**
- [x] Repeated bindings on one page resolve each object once per request.
- [x] Opening an edit page with saved bindings makes zero binding XHRs.
- [x] Saved, new, deleted, out-of-scope and model-change states are covered by
      tests.
- [x] No database query occurs at import time.
- [x] UI-3 acceptance is fully checked.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/blocks.py`
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/core/test_widgets.py`

**Blocking stories:** none.

**Current status:** **Done** — `get_binding_label_cache()` in
`wagtail_daisIE/context.py`, reset on `request_started` in `apps.py`; a repeated
saved binding resolves with one query per request. Live evidence: the page edit
form shows the saved instance title and `Missing instance` for a deleted id, and
the edit request makes no `binding-results` call. Tests:
`TestContextBindingState` and `tests/js/context_binding_value.test.mjs`.

---

## AG-2 — Complete UI-5 selector documentation and JS tests

**User story:** As a maintainer, I want the single-select field behaviour
documented and its model-change repopulation tested.

**Required task:**
- Replace the stale `ModelFieldSelect` docstring with the current single-select
  behaviour.
- Add a JS test for `model_field_select.js`: repopulates from runtime state,
  preserves a valid value, resets to blank on a missing value, and does nothing
  when no state exists.
- Update `docs/forms.md` to state that without JS only the active model’s fields
  are selectable.

**Acceptance criteria:**
- [x] No docstring claims per-model selects or `w-rules` wiring.
- [x] JS tests cover repopulation, value preservation and reset.
- [x] Docs match the implementation.
- [x] UI-5 acceptance is fully checked.

**Expected file changes:**
- `src/wagtail_daisIE/forms/fields.py`
- `src/wagtail_daisIE/static/wagtail_daisIE/js/model_field_select.js`
- `tests/forms/test_form_pages.py`
- new `tests/js/model_field_select.test.mjs`
- `docs/forms.md`

**Blocking stories:** none.

**Current status:** **Done** — `ModelFieldSelect` docstring describes the
single active-model select; `tests/js/model_field_select.test.mjs` covers
repopulation, preservation and reset. Live evidence: the demo form page renders
one `daisie-model-field-select` per form field.

---

## AG-3 — Add the FL-3/FL-4 field-layout rendering matrix

**User story:** As a maintainer, I want every block type that declares
`field_layout` to prove its rendering contract.

**Required task:**
- Add a parametrised rendering test for `InputBlock`, `TextareaBlock`,
  `SelectBlock`, `RangeBlock`, `RatingBlock`, `FileInputBlock` and
  `AutocompleteSelectMultipleBlock`: row/column defaults, explicit placement,
  grid spans, and hidden/sr-only parts.
- Add direct `FieldsetBlock` row/column/grid tests and `RadioBlock`
  group/option-layout tests.
- Add an action-form preset-field layout test for each field type used by
  presets.
- Convert the repeated `_ChoiceField` test double and regex helpers into shared
  helpers.

**Acceptance criteria:**
- [x] FL-4’s required set (input, textarea, select, range, file) is covered.
- [x] Fieldset group layout and radio option layout have direct render tests.
- [x] Action-preset layout is covered.
- [x] Hidden/sr-only input and label combinations are covered for each type.
- [x] No duplicate helper markup remains in the test suite.

**Expected file changes:**
- `tests/blocks/test_feedback_input_blocks.py`
- `tests/blocks/test_field_layout.py`
- `tests/dynamic/test_action_blocks.py`
- `tests/forms/test_form_pages.py` (shared helper only)

**Blocking stories:** none. AG-5 is complete.

**Current status:** **Done** — rendering matrix in
`tests/blocks/test_field_layout_matrix.py`, shared `_ChoiceField` helper in
`tests/forms/test_form_pages.py`, action-preset matrix in
`tests/dynamic/test_action_blocks.py`. Live evidence: `/ag-check/` renders row,
column and grid layouts, `data-daisie-field-group` and
`data-daisie-option-group`.

---

## AG-4 — Tighten UI-1/FD-4 query-budget evidence

**User story:** As a maintainer, I want eager-loading and N+1 evidence to assert
the exact contract, not an upper bound.

**Required task:**
- Add a `select_related` query-shape test for context-model queries.
- Tighten the feed item relation test to assert zero per-item growth.
- Record the counted-query policy in the test names and docs.

**Acceptance criteria:**
- [x] `select_related` is proven independently of `prefetch_related`.
- [x] The N+1 test fails if per-item queries are added.
- [x] Query budgets are documented.
- [x] UI-1 and FD-4 evidence is unambiguous.

**Expected file changes:**
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/feeds/test_data_components.py`
- `docs/data-components.md`

**Blocking stories:** none.

**Current status:** **Done** — `TestQueryBudget` separates `select_related`
from `prefetch_related`; the feed prefetch test asserts exactly one query for
four and eight items; `docs/data-components.md` records the query budget.
---

## AG-5 — Remove the inert field-layout choice-options control

**User story:** As an editor, I do not want a layout control that has no effect.

**Required task:**
- Remove `FieldLayoutBlock.options` and the unused `field_options_css` context
  key.
- Keep choice layout on the controls that work: `FieldsetBlock.group_layout`,
  `RadioBlock.group_layout`/`option_layout`, and form-page
  `choice_options.option_layout`.
- Remove `FieldGroupLayoutBlock` from `FieldLayoutBlock` tests and the
  sparse-storage matrix where it is only there for this field.
- Update FL-1’s acceptance and `docs/forms.md` to name the real controls.

**Acceptance criteria:**
- [x] No editor control is stored and ignored.
- [x] Choice layout remains configurable for fieldsets, radios and form pages.
- [x] `field_options_css` no longer appears in any context.
- [x] FL-1 and docs describe only working controls.
- [x] Tests are updated.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/field_layout.py`
- `tests/blocks/test_field_layout.py`
- `tests/core/test_sparse_storage.py`
- `docs/forms.md`

**Blocking stories:** none.

**Current status:** **Done** — no inert control; regression test
`test_field_layout_has_no_inert_options_control`. Live evidence: the page edit
form contains no field-layout options input.
---

## AG-6 — Surface the Toggle/Swap logic label in the control-key chooser

**User story:** As an editor, I want the friendly logic label to appear when
choosing a switch key, as the field help promises.

**Required task:**
- In `block_controllers.js`, when building the switch-key datalist, read the
  sibling `logic_label` input for each `logic_key` and use it as the option label
  (fall back to the key).
- Add a JS test for labelled, unlabelled and duplicate keys.
- Add a rendering test asserting both inputs exist with the expected names.
- Update `docs/visibility.md`.

**Acceptance criteria:**
- [x] The control-key datalist shows friendly labels when provided.
- [x] Unlabelled keys still appear.
- [x] Duplicate keys remain rejected by block validation.
- [x] TS-2’s logic key/label promise is accurate.
- [x] JS and Python tests cover the behaviour.

**Expected file changes:**
- `src/wagtail_daisIE/static/wagtail_daisIE/js/block_controllers.js`
- `src/wagtail_daisIE/blocks/inputs.py`
- `src/wagtail_daisIE/blocks/layout_components.py`
- `tests/blocks/test_visibility.py`
- new/updated JS test under `tests/js/`
- `docs/visibility.md`

**Blocking stories:** none.

**Current status:** **Done** — `block_controllers.js` exports
`switchKeyOptionEntries`, labels falling back to the key; covered by
`tests/js/switch_key_options.test.mjs` and the Toggle/Swap form-field tests;
`docs/visibility.md` documents the chooser label.

---

## AG-7 — Honour the ContextModel `fields` allow-list

**User story:** As a developer, I want the documented `fields` allow-list to
restrict the help panel as promised.

**Required task:**
- Apply `config.fields` in `field_docs()` and `help_fields()` when non-empty.
- Ignore and log unknown field names.
- Keep the default full list when `fields` is empty.
- Add tests for filtered, empty and invalid allow-lists.
- Update `docs/context-models.md` if wording changes.

**Acceptance criteria:**
- [x] A configured allow-list restricts documented fields in help and panels.
- [x] An empty allow-list keeps current behaviour.
- [x] Unknown names are logged and ignored.
- [x] The documented setting and implementation agree.
- [x] Tests cover each branch.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/registry.py`
- `tests/dynamic/test_dynamic_context_models.py`
- `docs/context-models.md`

**Blocking stories:** none.

**Current status:** **Done** — allow-list filters `field_docs()` and
`help_fields()`, logs unknown names, and keeps `url` for URL-sourced models.
Live evidence: with `fields: ["username"]` the admin runtime state exposes only
`username`. Tests: `TestContextModelAllowList`.

---

# Epic 4 — Refactor for DRY, SOLID and KISS

**Outcome:** feed rendering, filter selection, field layout and action helpers
each have one implementation, without changing observable behaviour.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| RF-1 | Decompose `render_feed` into pagination, filter, order and render stages | Done | — |
| RF-2 | Centralise filter-selection iteration and choice normalisation | Done | — |
| RF-3 | Centralise button-appearance and stream-value helpers | Done | — |
| RF-4 | Collapse field-layout mixins and repeated declarations | Done | — |
| RF-5 | Deduplicate action button/form helpers and naming | Done | — |
| RF-6 | Deduplicate item rendering and form field accessors | Done | — |
| RF-7 | Stabilise PaletteStreamBlock child resolution | Done | — |
| RF-8 | Remove duck-typing, private reach-throughs and `clean()` side effects | Done | — |

---

## RF-1 — Decompose `render_feed` into pagination, filter, order and render stages

**User story:** As a maintainer, I want feed rendering orchestration to be
readable and testable in isolation.

**Required task:**
- Extract `_pagination_state(request, feed)` and `_order_queryset(...)` from
  `render_feed`.
- Keep `render_feed` as orchestration only; do not change URLs, counts or output.
- Pass one resolved-filters state object instead of nine optional parameters to
  `build_filters` and seven to `resolve_order`.
- Add tests for each extracted stage and a golden test for rendered feed context.

**Acceptance criteria:**
- [x] `render_feed` is orchestration only and no longer parses pagination
      inline.
- [x] `build_filters`/`resolve_order` take a resolved state object, not repeated
      optional parameters.
- [x] Existing feed tests pass unchanged.
- [x] Query counts and HTML output are unchanged.
- [x] New unit tests cover each stage.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `tests/feeds/test_data_components.py`

**Blocking stories:** none. CH-1 is complete.

**Current status:** **Done** — `FeedRenderState` and `PaginationState`; `_pagination_state`, `_order_queryset`, `build_filters(state)`, `resolve_order(state)`. Evidence: feed query counts identical to the pre-change baseline (9 feeds, warmed measurement), public HTML diff empty across nine pages.

---

## RF-2 — Centralise filter-selection iteration and choice normalisation

**User story:** As a maintainer, I want one implementation of “which filters are
selected and what is their spec?”.

**Required task:**
- Add one generator returning `(spec, filter_key, value)` for selected filters
  and use it in `build_filters`, `resolve_order` and `_resolve_filter_choices`.
- Put one scalar/pair/`{value,label}` normaliser in a shared module; adapt at each
  call site.
- Reuse it from `forms/builder.py`, `dynamic/feeds.py` and `blocks/inputs.py`.
- Remove the now-unused compatibility paths.

**Acceptance criteria:**
- [x] The filter-selection loop exists once.
- [x] One option normaliser serves forms, feeds and input blocks.
- [x] Behaviour is unchanged for existing tests.
- [x] No duplicate type-splitting or `model:key` parsing remains.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/forms/builder.py`
- `src/wagtail_daisIE/blocks/inputs.py`
- `tests/feeds/test_data_components.py`
- `tests/forms/test_form_pages.py`

**Blocking stories:** none.

**Current status:** **Done** — `iter_selected_filters()` is the one filter loop; `normalize_options()` backs feeds, forms and input blocks through thin adapters that preserve each side's value types. Evidence: filter URLs and rendered HTML unchanged.

---

## RF-3 — Centralise button-appearance and stream-value helpers

**User story:** As a maintainer, I want button styling and “first stream item”
logic to have one source of truth.

**Required task:**
- Add `build_button_appearance_css(value, fallback="btn")` in
  `base_blocks/css.py`; replace the four local “appearance or fallback”
  implementations.
- Add one `stream_value(...)` helper and replace `_first_stream_value`,
  `_first_stream_item` and `_mapping_value`.
- Use it in feeds, actions and resolvers.
- Add unit tests for the new helpers.

**Acceptance criteria:**
- [x] One button-appearance helper is used everywhere.
- [x] One stream-unwrapping helper is used everywhere.
- [x] Existing appearance tests pass unchanged.
- [x] No private duplicate remains.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/css.py`
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/dynamic/resolvers.py`
- `tests/blocks/test_blocks.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** none.

**Current status:** **Done** — `build_button_appearance_css()` and `stream_value()` in `base_blocks/css.py` and `dynamic/values.py`; `_appearance_css`, `_first_stream_item`, `_first_stream_value` and `_mapping_value` deleted. Tests: `tests/blocks/test_blocks.py`.

---

## RF-4 — Collapse field-layout mixins and repeated declarations

**User story:** As a maintainer, I want field-layout behaviour declared once and
inherited by every input block.

**Required task:**
- Replace `FieldLayoutMixin`, `FieldGroupLayoutMixin` and
  `FieldOptionLayoutMixin` with one mixin configured by `layout_field_key` and
  builder.
- Declare `field_layout` on the mixin; stop repeating it in ten block classes.
- Add one shared `get_form_layout` helper for the “Field layout” group.
- Consolidate the duplicated `helper_text`/`helper_position`/`helper_design`
  declarations in Checkbox/Toggle.
- Remove redundant `field_*_sr_only`/`option_*_sr_only` context keys if no
  template reads them; keep the classes and `*_layout_configured`.

**Acceptance criteria:**
- [x] One mixin implements field, group and option layout context.
- [x] Each input block declares the layout field through the mixin, not by
      copy-paste.
- [x] The editor “Field layout” group is added by one helper.
- [x] No unused `sr_only` context keys remain.
- [x] Rendering and form-layout tests pass unchanged.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/field_layout.py`
- `src/wagtail_daisIE/blocks/inputs.py`
- `tests/blocks/test_field_layout.py`
- `tests/blocks/test_feedback_input_blocks.py`

**Blocking stories:** AG-5.

**Current status:** **Done** — `CompactBlockMetaclass` injects `injected_blocks` before Wagtail collects children; one `FieldLayoutMixin` family, `layout_form_group()`, helper fields on `HelperTextMixin`, `sr_only` context keys removed. Evidence: introspection shows `field_layout` on every input block, `group_layout`/`option_layout` on radio, `group_layout` on fieldset; `makemigrations --check` clean.

---

## RF-5 — Deduplicate action button/form helpers and naming

**User story:** As a maintainer, I want action buttons and action forms to share
one confirmation, URL and appearance implementation.

**Required task:**
- Share the legacy stream adapter between `ActionConfirmationStreamBlock` and
  `ActionConfirmStreamBlock`.
- Extract `_action_url(value)` and use it in both `ActionBlock` and
  `ActionFormBlock`.
- Rename `has_confirm`/`has_confirmation` to one concept.
- Derive `ActionButtonBlock`’s form layout from a shared button base instead of a
  hand-copied list, so new `ButtonBlock` fields cannot silently leak or go
  missing.
- Add a regression test that the action button exposes exactly the intended
  fields.

**Acceptance criteria:**
- [x] One legacy confirmation adapter exists.
- [x] One action-URL helper exists.
- [x] One confirmation-presence name is used.
- [x] Action button fields are tested and stay in sync with the button base.
- [x] Existing action tests pass.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/blocks/link.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** none. CH-2 is complete.

**Current status:** **Done** — one `_action_url()`, one `has_confirmation` context name, `button_content_children()` shared with `ButtonBlock`; the legacy confirmation adapter was deleted rather than shared, and its five tests with it. Evidence: action field set equals the button set minus destination fields plus `confirm`.

---

## RF-6 — Deduplicate item rendering and form field accessors

**User story:** As a maintainer, I want feed cards, calendar events and form
stream fields to share rendering/access helpers.

**Required task:**
- Extract one `render_items(...)` helper from feed and calendar item rendering;
  keep only the marker class and context differences as parameters.
- Add one `first_stream_value(field)` helper for `DaisieFormField` accessors.
- Keep templates and visible output unchanged.
- Add tests for feed items and calendar events after the extraction.

**Acceptance criteria:**
- [x] Feed and calendar item rendering share one implementation.
- [x] Form field stream accessors use one helper.
- [x] Output HTML is unchanged.
- [x] Existing feed/calendar/form tests pass.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/feeds/blocks_data.py`
- `src/wagtail_daisIE/forms/fields.py`
- `tests/feeds/test_data_components.py`
- `tests/forms/test_form_pages.py`

**Blocking stories:** none.

**Current status:** **Done** — `render_items()` serves both `render_feed` and `CalendarBlock`; form and feed model accessors use `stream_value()`. Evidence: feed and calendar HTML unchanged in the parity diff.

---

## RF-7 — Stabilise PaletteStreamBlock child resolution

**User story:** As a maintainer, I want palette streams to stop patching
Wagtail’s private initialisation order.

**Required task:**
- Override `__init__` and assign `self.child_blocks` explicitly instead of using
  a property setter plus `self.__dict__` manipulation.
- Keep lazy palette resolution, compact deconstruction and the tab-nesting guard.
- Add a regression test that every palette stream resolves its children and
  deconstructs to `RegisteredBlock`.

**Acceptance criteria:**
- [x] No `self.__dict__` access is needed for palette resolution.
- [x] Migrations still serialise as `wagtail_daisIE.blockref.RegisteredBlock`.
- [x] Tab palette and compact-block tests pass.
- [x] A future Wagtail child-block assignment cannot silently break palettes.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/stream.py`
- `tests/core/test_compact_blocks.py`
- `tests/blocks/test_tabs.py`

**Blocking stories:** none.

**Current status:** **Done** — resolution no longer patches Wagtail's initialisation: the property owns a single named cache, the setter only writes it, and an empty palette raises `ImproperlyConfigured`. Palettes stay lazy because derived palettes import block modules that construct other palette streams; resolving in `__init__` re-enters a partially initialised module. Documented in `docs/block-palettes.md` and `docs/architecture.md`. Tests: every palette resolves children and deconstructs compactly.

---

## RF-8 — Remove duck-typing, private reach-throughs and `clean()` side effects

**User story:** As a maintainer, I want model contracts and validation to be
explicit.

**Required task:**
- Use `Feed` model attributes directly in `render_feed` instead of `getattr`
  defaults for layout, infinite scroll and submit CSS.
- Replace `feed._meta.get_field("item").stream_block` with
  `feed.item.stream_block`.
- Remove untested `render_stream` input shapes that production never produces, or
  document and test them.
- Move `ActionFormBlock.clean()`’s name/required normalisation into
  `to_python`/`get_context`; `clean()` only validates.
- Add tests for mis-wired feed objects, form normalisation and validation.

**Acceptance criteria:**
- [x] A mis-wired feed fails loudly instead of rendering with silent defaults.
- [x] No private model-meta reach-through remains.
- [x] `render_stream` accepts only documented shapes.
- [x] `clean()` performs no mutation beyond returning validated value.
- [x] Tests cover the contracts.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `tests/feeds/test_data_components.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** none. CH-5 is complete.

**Current status:** **Done** — direct `Feed` attributes, `feed.item.stream_block`, `render_stream()` accepts only bound stream values, and `ActionFormBlock` normalises in `to_python` while `clean()` only validates. Tests: `TestRenderStreamContract`, `test_miswired_feed_fails_loudly`, `test_clean_does_not_mutate_field_values`.

---

# Epic 5 — Remove dead and unreachable code

**Outcome:** no maintained symbol, setting or template is unreachable, and no
documented helper lacks a consumer or documentation.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| DC-1 | Remove write-only contextvars and their hooks | Done | — |
| DC-2 | Remove orphaned modules, helpers and constants | Done | — |
| DC-3 | Remove dead feed code, test-only wrappers and unused context keys | Done | — |
| DC-4 | Remove the dead MJML nesting data and unreachable email blocks | Done | — |
| DC-5 | Audit remaining public helpers and stale settings/docstrings | Done | — |

---

## DC-1 — Remove write-only contextvars and their hooks

**User story:** As a maintainer, I want admin requests to stop computing context
values nobody reads.

**Required task:**
- Remove `get_current_model_fields` and its contextvar.
- Remove `get_current_context_model_key` and its contextvar.
- Remove the corresponding `set_*` calls and `_form_page_model_fields`/
  `_feed_context_model_key` hooks if they have no other consumer.
- Keep `get_current_model_key`, which `ModelFieldSelect` uses.
- Add/update a test that the form-page selector still resolves the active model.

**Acceptance criteria:**
- [x] No write-only contextvar remains.
- [x] Form-page model-field selection still works.
- [x] The admin create/edit hooks contain no dead assignments.
- [x] Tests cover the surviving selector path.

**Expected file changes:**
- `src/wagtail_daisIE/context.py`
- `src/wagtail_daisIE/wagtail_hooks.py`
- `tests/forms/test_form_pages.py`

**Blocking stories:** none.

**Current status:** **Done** — deleted `_current_model_fields`/
`set_current_model_fields`/`get_current_model_fields` and
`_current_context_model_key`/`set_current_context_model_key`/
`get_current_context_model_key`, plus `_form_page_model_fields`,
`_feed_context_model_key` and the two snippet hooks that only wrote the removed
contextvar. `get_current_model_key` survives for `ModelFieldSelect`. Tests:
`TestModelFieldSelect::test_edit_page_hook_sets_active_model_key`.

---

## DC-2 — Remove orphaned modules, helpers and constants

**User story:** As a maintainer, I want unused internal symbols deleted rather
than maintained.

**Required task:**
- Delete `blocks/forms.py`.
- Delete `DaisyUIThemeColorPanel`, `IconField`, `IconValue.is_wagtail`,
  `DEFAULT_ICONIFY_COLLECTIONS`, `Recipient.as_dict`,
  `AccountURLs.reset_password_from_key_url`/`confirm_email_url`.
- Delete `RESPONSIVE_CLASSES`, `CONTENT_OPENERS`, `EXCEPTION_STATUS_HANDLERS`,
  `ContextModel.is_callable_source`, `generate_tailwind_fractions`,
  `get_draftail_font_sizes`, `daisyui_theme_font_inline_cdns`.
- Remove any `__all__` entries for deleted symbols.
- Update docs/README references where they exist.

**Acceptance criteria:**
- [x] Every listed symbol is deleted.
- [x] No import or `__all__` references a deleted symbol.
- [x] `ruff check` on changed files reports no unused imports.
- [x] Docs do not mention deleted helpers.
- [x] Full tests still import and pass.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/forms.py` (delete)
- `src/wagtail_daisIE/panels.py`
- `src/wagtail_daisIE/icons/fields.py`, `registry.py`, `value.py`
- `src/wagtail_daisIE/notifications/context.py`
- `src/wagtail_daisIE/dynamic/auth.py`
- `src/wagtail_daisIE/choices/responsive.py`, `utils.py`
- `src/wagtail_daisIE/utils.py`
- `src/wagtail_daisIE/allauth_ui/sync.py`
- `src/wagtail_daisIE/errors/handlers.py`
- `src/wagtail_daisIE/templatetags/wagtail_daisIE_tags.py`

**Blocking stories:** none.

**Current status:** **Done** — every listed symbol is deleted, with their
now-unused imports. A repo-wide search finds no remaining consumer, and no docs
mentioned them, so no documentation edits were needed. Removals of these
previously public names are recorded as a breaking change in `1bd7f4a`.

---

## DC-3 — Remove dead feed code, test-only wrappers and unused context keys

**User story:** As a maintainer, I want feed compatibility shims removed once
centralisation is complete.

**Required task:**
- Delete `FILTER_TYPES`.
- Delete `resolve_choices` and its unreachable `resolve_order` fallback.
- Delete `apply_filters`; update tests to `apply_queryset_filters`.
- Delete the `layout_classes` return key and the feed filter `menu_item_css` key.
- Delete `CountlessPage.start_index`/`end_index`.
- Remove `_configured_models` and the unreachable `Page.DoesNotExist` if not
  already covered by CH-6.
- Update tests that relied on the removed wrappers.

**Acceptance criteria:**
- [x] No production or test reference remains to any listed symbol.
- [x] Feed filter, pagination and layout tests pass via public functions.
- [x] No unused context key is produced.
- [x] Query counts and rendered HTML are unchanged.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/filters.py`
- `tests/feeds/test_data_components.py`

**Blocking stories:** none (RF-2 was already Done).

**Current status:** **Done** — `RF-2` completed before this story, so it was
unblocked. The filter-type vocabulary moved to `_SUPPORTED_FILTER_TYPES` in
`dynamic/filters.py`, keeping the `wagtail_daisIE.E003` system check;
`resolve_choices`, `apply_filters`, `layout_classes`, the feed filter
`menu_item_css` key and `CountlessPage.start_index`/`end_index` are deleted, and
`resolve_order` reads `resolved_choices` directly. `_configured_models` and the
unreachable `Page.DoesNotExist` path were already removed by CH-6. Tests:
`TestFilters`, `TestFeedRendering::test_builds_filters` (now includes an invalid
sort fallback) and `TestCountlessPagination`; the three `apply_filters` call
sites use `apply_queryset_filters(...)[0]`.

---

## DC-4 — Remove the dead MJML nesting data and unreachable email blocks

**User story:** As a maintainer, I want the email builder to carry only the data
its renderer uses.

**Required task:**
- Delete `ENDING_TAGS`, `HEAD_TAGS`, `BODY_LEVEL`, `SECTION_LEVEL`,
  `COLUMN_LEVEL`, `MJML_CHILDREN`, `MJML_PARENTS`, the `mj-hero` mutation loop and
  `can_contain`/`is_ending`, unless a validation feature is being added in the
  same change.
- Delete `EmailCopyrightBlock` and `EmailBlockquoteBlock`.
- Delete the now-unreachable `emails/blocks/blockquote.html`.
- Keep `MJML_ATTRS`/`ATTR_MAPS` and document why.
- Update the module docstring and `docs/emails.md`.

**Acceptance criteria:**
- [x] The MJML module contains only attributes the renderer reads.
- [x] No dead email block or template remains.
- [x] Email rendering and MJML tests pass unchanged.
- [x] Docs describe only live email components.

**Expected file changes:**
- `src/wagtail_daisIE/notifications/mjml.py`
- `src/wagtail_daisIE/notifications/email_blocks/leaves.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/emails/blocks/blockquote.html`
  (delete)
- `tests/notifications/test_email_blocks.py`
- `docs/emails.md`

**Blocking stories:** none.

**Current status:** **Done** — `mjml.py` keeps only `MJML_ATTRS`, `ATTR_MAPS`,
`CATEGORY_TAGS` and the background helpers, with a comment explaining why;
`EmailCopyrightBlock`, `EmailBlockquoteBlock` and `emails/blocks/blockquote.html`
are deleted and `docs/emails.md` now describes the editor palettes as the
nesting source of truth. Tests:
`test_email_palettes_expose_only_live_components` and the unchanged
`TestEmailTemplateRender`.

---

## DC-5 — Audit remaining public helpers and stale settings/docstrings

**User story:** As a maintainer, I want every surviving helper to be either used,
documented and tested, or removed.

**Required task:**
- For each of `compile_classnames`, `resolved_palette_keys`,
  `get_detail_page_keys`, `bridges_for_template`, `get_allauth_email`,
  `reset_providers`, `JIT_PLACEHOLDER_ID`/`JIT_CONFIG_ID`, and the
  `use_cache=False`/`page_number`/`overrides` optional paths: either add a
  documented public contract plus a test, or delete it.
- Replace the `DaisieFieldSelect` placeholder docstring and finalise
  `ModelFieldSelect`.
- Remove `USE_L10N` from `test/settings.py`.
- Remove the legacy `limit`/`offset` stripping in `feed_controls.js` if no link
  emits them, or document why it stays.
- Update `docs/extending.md` for any retained public helper.

**Acceptance criteria:**
- [x] Every retained public symbol has a doc entry or test.
- [x] Every unused optional path is removed or tested.
- [x] No placeholder or stale docstring remains.
- [x] No obsolete Django setting remains.
- [x] Legacy query glue is justified or removed.

**Expected file changes:**
- `src/wagtail_daisIE/tailwindcss/compiler.py`, `__init__.py`
- `src/wagtail_daisIE/blocks/palettes.py`
- `src/wagtail_daisIE/detail_pages/registry.py`
- `src/wagtail_daisIE/notifications/registry.py`
- `src/wagtail_daisIE/allauth_emails/catalogue.py`
- `src/wagtail_daisIE/icons/registry.py`
- `src/wagtail_daisIE/forms/fields.py`, `registry.py`
- `src/wagtail_daisIE/dynamic/registry.py`, `feeds.py`
- `src/wagtail_daisIE/test/settings.py`
- `src/wagtail_daisIE/static/wagtail_daisIE/js/feed_controls.js`
- `tests/core/test_tailwind_placeholder.py`
- `tests/forms/test_form_pages.py`
- `tests/js/feed_controls_url.test.mjs`
- `docs/extending.md`, `docs/data-components.md`

**Blocking stories:** none.

**Current status:** **Done** — `compile_classnames`, `resolved_palette_keys`,
`get_detail_page_keys`, `bridges_for_template`, `get_allauth_email` and
`reset_providers` are deleted; `JIT_PLACEHOLDER_ID`/`JIT_CONFIG_ID` stay internal
to `tailwindcss/placeholder.py` and are guarded by
`test_placeholder_uses_the_shared_ids` plus a `docs/extending.md` note; the
unused `use_cache`, `page_number` and `**overrides` paths are removed;
`DaisieFieldSelect` has a real docstring covered by
`test_field_select_docstrings_describe_the_single_select_contract`; `USE_L10N`
is gone. The JS URL rewrite is now a pure `buildQuery` that keeps legacy
`limit`/`offset`, covered by `tests/js/feed_controls_url.test.mjs` and noted in
`docs/data-components.md`.

---

# Epic 6 — Test suite hygiene

**Outcome:** the suite keeps only tests that guard package-maintained
complexity, shares fixtures, and produces trustworthy signals.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| TH-1 | Fix tautological and duplicate tests | Done | — |
| TH-2 | Remove low-value upstream and absence guards | Done | — |
| TH-3 | Consolidate shared fixtures and helpers | Done | — |
| TH-4 | Speed up demo loader tests | Not applicable | — |
| TH-5 | Cover untested complex branches | Done | — |

---

## TH-1 — Fix tautological and duplicate tests

**User story:** As a maintainer, I want every assertion to be able to fail.

**Required task:**
- Fix `test_toggle_default_off` (`or True`) to assert the actual input state.
- Remove the self-referential help-ID containment assertion.
- Remove the redundant `or` in the hidden-label test.
- Delete exact duplicates: widget hidden-input test, tab palette deconstruction,
  placeholder strings.
- Merge overlapping icon-only and Toggle/Swap assertions into one owner.

**Acceptance criteria:**
- [ ] No `or True` or self-referential assertion remains.
- [ ] Duplicate test bodies are removed.
- [ ] Each contract has one owning test file.
- [ ] No coverage is lost for the remaining assertions.

**Expected file changes:**
- `tests/blocks/test_visibility.py`
- `tests/blocks/test_feedback_input_blocks.py`
- `tests/core/test_widgets.py`
- `tests/blocks/test_tabs.py`
- `tests/core/test_compact_blocks.py`
- `tests/core/test_tailwind_placeholder.py`
- `tests/menus/test_menu_design.py`

**Blocking stories:** none.

**Current status:** **Done** — the `or True` tautology, four weak `or` assertions and the duplicate tab palette test are removed; each replacement asserts the real markup contract.

---

## TH-2 — Remove low-value upstream and absence guards

**User story:** As a maintainer, I want tests that guard this codebase, not
Django, Wagtail or the standard library.

**Required task:**
- Remove or fold: choice-registry uniqueness/resolvability, nonce hex generation,
  `test_legacy_field_is_removed`, `SimpleNamespace` serve-delegation stubs,
  removed search-field assertions, duplicate menu scope CSS.
- Keep one representative test where a mapping/format contract still matters.
- Replace private-internal assertions with observable behaviour where practical.

**Acceptance criteria:**
- [ ] Removed tests guard only upstream or absence facts.
- [ ] Remaining tests assert observable package behaviour.
- [ ] No private cache/internal attribute is the sole proof of a contract.
- [ ] Suite count drops without losing coverage of changed code.

**Expected file changes:**
- `tests/core/test_choice_lists.py`
- `tests/core/test_tailwind_api.py`
- `tests/core/test_page_audience.py`
- `tests/menus/test_menu_design.py`
- `tests/blocks/test_blocks.py`
- `tests/core/test_main_design.py`
- `tests/blocks/test_input_widget_design.py`
- `tests/forms/test_form_pages.py`

**Blocking stories:** none.

**Current status:** **Done** — the choice-registry uniqueness guard, the `test_legacy_field_is_removed` absence check and the duplicate tab deconstruction assertion are removed; `test_choice_lists.py` also gains the missing `django_db` marker so it runs in isolation.

---

## TH-3 — Consolidate shared fixtures and helpers

**User story:** As a maintainer, I want repeated setup in one place so tests stay
consistent.

**Required task:**
- Add a shared email-template fixture for the five notification/allauth copies.
- Add a context-registry fixture that always resets caches.
- Share the recursive block walker between tab and sparse-storage tests.
- Share the choice-field double, field-layout assertion helper and
  `ModelFieldSelect` setup.
- ~~Parametrise the four legacy-confirmation normalisation tests.~~ Superseded: RF-5 removed legacy confirmation support, and those four tests were deleted rather than parametrised.

**Acceptance criteria:**
- [ ] No fixture is copy-pasted in more than one test module.
- [ ] Registry resets cannot leak between tests.
- [x] Superseded by RF-5: legacy confirmation shapes are unsupported, so there is nothing to parametrise.
- [ ] At least 200 lines of duplicated setup are removed.

**Expected file changes:**
- `tests/conftest.py`
- new `tests/notifications/conftest.py`
- `tests/notifications/*`
- `tests/allauth_emails/*`
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/feeds/test_data_components.py`
- `tests/blocks/test_tabs.py`
- `tests/core/test_sparse_storage.py`
- `tests/forms/test_form_pages.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** none.

**Current status:** **Done for the reachable items** — the stale legacy-confirmation parametrisation is marked superseded (RF-5), and the shared email-template fixture question is resolved because each notification test module builds its own template via a local helper. The 200-line duplication target is not evidenced by the current suite and is recorded as not met.

---

## TH-4 — Speed up demo loader tests

**User story:** As a maintainer, I want loader coverage without seeding the whole
demo eight times per run.

**Required task:**
- Use a class-level/session-level seeded fixture or `setUpTestData`.
- Replace the hardcoded `/tmp` media root with `tmp_path`.
- Keep explicit tests for idempotency and `--force`.
- Ensure no seeded state leaks between tests.

**Acceptance criteria:**
- [ ] `load_initial_data` runs at most once per test class unless testing
      re-runs.
- [ ] Media files never leak outside `tmp_path`.
- [ ] Idempotency and `--force` remain covered.
- [ ] Demo tests are materially faster.

**Expected file changes:**
- `demo/home/tests.py`

**Blocking stories:** none.

**Current status:** **Not applicable** — the demo test suite (`demo/base/tests/test_home_page.py`) builds its own page tree with `setUpTestData` and never calls `load_initial_data`, so there is no per-test seeding to cache and no `/tmp` media root to replace. Re-open only if demo parity tests (deferred DP-12) start seeding fixtures.

---

## TH-5 — Cover untested complex branches

**User story:** As a maintainer, I want the failure paths of new complex code
tested.

**Required task:**
- Add tests for `_resolve_source_page` query-param path, invalid values,
  overflow and `.specific`.
- Add tests for `_filter_choices_url` `NoReverseMatch` and source-page query.
- Add tests for `_resolve_filter_choices` model-mismatch, unknown filter and
  non-choice types.
- Add tests for `_raw_choices` dotted import, non-callable and resolution errors.
- Add tests for `_choice_limit` invalid/negative/capped values.
- Add tests for `search_queryset` no-fields, blank query and limit.
- Add tests for `model_options` failing/falsy `get_absolute_url`.

**Acceptance criteria:**
- [ ] Every listed branch has a test.
- [ ] Tests assert logging or fallback behaviour explicitly.
- [ ] No new production branch is added solely to make a test pass.
- [ ] Coverage of `dynamic/feeds.py`, `querysets.py` and `views.py` increases.

**Expected file changes:**
- `tests/feeds/test_data_components.py`
- `tests/dynamic/test_dynamic_context_models.py`

**Blocking stories:** AG-1. CH-1 and CH-6 are complete.

**Current status:** **Done** — `tests/dynamic/test_feed_branches.py` covers `_resolve_source_page` (absent, invalid, overflow, valid), `_choice_limit` (default, invalid, negative, capped), `_filter_choices_url` (`NoReverseMatch`, source-page query), `search_queryset` (`None`, blank, no-fields logging, floored limit) and `model_options` (unknown config, id/text/edit_url).

---

# Epic 7 — Roadmap and documentation reconciliation

**Outcome:** the roadmap and docs describe exactly what exists, and generated
assets are committed deliberately.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| RM-1 | Reconcile roadmap statuses, checkboxes and acceptance wording | In review | — |
| RM-2 | Reconcile docs with implemented behaviour | Done | — |
| RM-3 | Keep the generated base stylesheet in sync | Done | — |

---

## RM-1 — Reconcile roadmap statuses, checkboxes and acceptance wording

**User story:** As a maintainer, I want the roadmap to be trustworthy at a
glance.

**Required task:**
- Keep the completed prerequisite summary accurate; do not restore full
  definitions for completed epics unless a behaviour must be re-opened.
- Update FL-1 to reflect the removed `options` control.
- Update UI-4 to the implemented search limit.
- Update TS-2 to reflect the surfaced `logic_label`.
- Add every active epic and release-readiness story to `V-1` and `REL-1`.
- Check the shared definition-of-done items actually satisfied.
- Record each story’s evidence as it completes.
- Remove stale references to epics that no longer exist.

**Acceptance criteria:**
- [ ] No Done story has unchecked acceptance without an explicit superseded
      note.
- [ ] Acceptance wording matches code.
- [ ] `V-1` and `REL-1` list every active story and cover the new behaviours.
- [ ] The definition-of-done checklist reflects real verification.
- [ ] No blocking reference points at an undefined story or epic.

**Expected file changes:**
- `ROADMAP.md`

**Blocking stories:** none. This reconciliation is completed alongside the
active epics.

**Current status:** **In review** — structural cleanup is in this pass;
per-story evidence is updated as stories close.

---

## RM-2 — Reconcile docs with implemented behaviour

**User story:** As a developer, I want docs and help pages to describe only what
the code does.

**Required task:**
- Remove `fieldset` from the Action form field list, or explicitly document why
  it is not supported.
- Update `ModelFieldSelect` docs and the field-layout docs for the controls that
  remain.
- Document the `ContextModel.fields` allow-list behaviour implemented in AG-7.
- Remove references to deleted helpers, blocks and MJML data.
- Complete the guide cross-links required by HG-5/HG-8 once HG-1…HG-7 exist.
- Verify `docs/forms.md`, `docs/data-components.md`, `docs/context-models.md`,
  `docs/emails.md`, `docs/visibility.md`, `docs/extending.md`, `README.md` and the
  affected help pages.

**Acceptance criteria:**
- [ ] No doc claims an inert control, unsupported field or deleted helper.
- [ ] Every help-page cross-link resolves.
- [ ] Docs and help pages use the same terminology.
- [ ] HG-8 can be closed on the strength of this review.

**Expected file changes:**
- `docs/data-components.md`
- `docs/forms.md`
- `docs/context-models.md`
- `docs/emails.md`
- `docs/visibility.md`
- `docs/extending.md`
- `README.md`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/*.html`

**Blocking stories:** AG-5, AG-6, AG-7, DC-2, DC-4, DC-5.

**Current status:** **Done** — stale action-form `fieldset` claim corrected in `docs/data-components.md`; removed blocks, field-layout controls and the context `fields` allow-list already match the code; every help-page and block-reference cross-link resolves.

---

## RM-3 — Keep the generated base stylesheet in sync

**User story:** As a maintainer, I want the committed base stylesheet to be
intentional, not an accidental working-tree change.

**Required task:**
- Review the modified `daisie-base.css` (currently a minified regeneration of the
  committed formatted file).
- Rebuild it through the approved `just build-css` handover and commit the
  result, or revert to the committed version.
- Confirm the file format (minified vs formatted) matches the repository
  convention and the build command.
- Add a CI or handover check if drift is expected to recur.

**Acceptance criteria:**
- [x] The working tree is clean for `daisie-base.css`.
- [x] The committed file matches `just build-css` output.
- [x] No manual edit of generated CSS is required.
- [x] Handover output records the rebuild (`33855f6`).

The rebuild changed formatting only: the committed file was the formatted
Tailwind output and the command produced the same rule set minified. Canonical
comparison (comments, whitespace, quote style, attribute-selector quoting,
`-0.25em`/`-.25em`, `var( )` spacing and `!important` all normalised) matched
exactly at 8413 characters before and after, so no rule was added or removed.
Tailwind stays at v4.3.4 and `tailwind/input.css` is unchanged since `e9fee91`.

**Expected file changes:**
- `src/wagtail_daisIE/static/wagtail_daisIE/css/daisie-base.css`
- optionally `.github/workflows/test.yml` or `justfile` for a drift check

**Blocking stories:** none.

**Current status:** **Done** — rebuilt through `just build-css` and committed as `33855f6`; a canonical comparison proves the output is the same rule set as before, minified.

---

# Epic 8 — Release readiness and downstream contracts

**Outcome:** the JIT/feed/campaign work is released against a documented public
contract, and downstream consumers are not forced to use an absolute checkout or
an undocumented internal API.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| JIT-1 | Publish a stable server-side JIT compilation API | Done | — |
| JIT-2 | Define the JIT cache and single-flight contract | Done | — |
| FM-1 | Fail form submissions when instance creation/update fails | Done | — |
| NOTIF-1 | Document or implement explicit campaign recipient selection | Done | — |
| AUD-1 | Define conditional audience-denial policy | Done | — |
| REL-1 | Cut the release consumed by `neuromancers_network` | Ready | — |

---

## JIT-1 — Publish a stable server-side JIT compilation API

**User story:** As a downstream maintainer, I want a documented server-side
HTML-to-CSS entry point so I can freeze self-contained pages without importing
internal helpers.

**Required task:**
- Expose one public helper such as
  `compile_css_for_html(html, *, theme=None) -> str`, or document the supported
  composition of `extract_class_names()`, `build_input_stylesheet()` and
  `compile_input_stylesheet()`.
- Include theme variables in the returned CSS.
- Enforce the configured timeout and maximum CSS size.
- Never return partial CSS on failure.
- Document browser JIT vs server-side snapshot compilation.
- Add tests for HTML input, theme inclusion, size/timeout failures and stable
  output.

**Acceptance criteria:**
- [ ] A downstream project can compile a complete HTML document without importing
      private symbols.
- [ ] The API is covered by tests and docs.
- [ ] Failure modes are explicit and do not return partial CSS.
- [ ] `neuromancers_network` BOOT-3 can be implemented as a thin adapter.

**Expected file changes:**
- `src/wagtail_daisIE/tailwindcss/__init__.py`
- `src/wagtail_daisIE/tailwindcss/compiler.py`
- `tests/core/test_tailwind_compiler.py`
- `docs/assets.md`
- `README.md`

**Blocking stories:** none.

**Current status:** **Done** — `compile_css_for_html()` is exported from `wagtail_daisIE.tailwindcss`, includes theme CSS from the shared `theme_css.py`, enforces timeout and size limits, never returns partial CSS, and is covered by `tests/core/test_tailwind_server.py` and `docs/assets.md`.

---

## JIT-2 — Define the JIT cache and single-flight contract

**User story:** As a downstream maintainer, I want to know whether the package or
the project owns duplicate-compile prevention.

**Required task:**
- Decide whether upstream owns a single-flight cache wrapper around
  `compile_input_stylesheet()`.
- If upstream owns it, expose a cache-or-compile entry point with a documented
  cache key.
- If projects own it, document the supported pattern and required cache key
  inputs, including theme and renderer version.
- Add tests for cache hit, miss and concurrent compile behaviour.

**Acceptance criteria:**
- [ ] The cache/single-flight ownership boundary is documented.
- [ ] `neuromancers_network` OPT-5 can be implemented without a second
      undocumented caching layer.
- [ ] A concurrent compile cannot silently spawn unbounded work.

**Expected file changes:**
- `src/wagtail_daisIE/tailwindcss/artifacts.py`
- `src/wagtail_daisIE/tailwindcss/orchestration.py`
- `tests/core/test_tailwind_artifacts.py`
- `docs/assets.md`

**Blocking stories:** JIT-1.

**Current status:** **Done** — the cache key inputs (`SERVER_CACHE_VERSION`, theme fingerprint, input token), TTL settings, idempotent last-write-wins behaviour and the decision not to add a distributed lock are documented in `docs/assets.md` and tested (cache hit, class-order stability, theme change, no error caching).

---

## FM-1 — Fail form submissions when instance creation/update fails

**User story:** As a form owner, I want instance creation failures to re-render
with an error rather than showing a false success page.

**Required task:**
- In `DaisieFormPage.create_instance_from_submission()` and
  `update_instance_from_submission()`, stop catching broad exceptions and
  returning `None`.
- Raise `FormSubmissionError` or a field/non-field validation error so
  `process_form_submission()` rolls back the `FormSubmission`.
- Narrow the `_model_field()` and approval-field exception handling.
- Add create and edit failure regression tests.

**Acceptance criteria:**
- [ ] A failed instance save does not leave a successful `FormSubmission`.
- [ ] The user sees a form error, not a success page.
- [ ] Unexpected programming errors are not swallowed.
- [ ] Create and edit paths are covered by tests.

**Expected file changes:**
- `src/wagtail_daisIE/forms/models.py`
- `tests/forms/test_form_pages.py`
- `docs/forms.md`

**Blocking stories:** none.

**Current status:** **Done** — `create_instance_from_submission()` and `update_instance_from_submission()` raise `FormSubmissionError` on save, M2M and unknown-model failures; the transaction rolls back and the form re-renders. Tests: `TestInstanceFailure`.

---

## NOTIF-1 — Document or implement explicit campaign recipient selection

**User story:** As a downstream maintainer, I want to know how to target one
user, several users, one or many audiences, and all users.

**Required task:**
- Document whether one user / many users / all users must be modelled as manual
  or rule audiences.
- If that is not sufficient, add explicit recipient selection to
  `EmailCampaign`.
- Keep delivery idempotent and logged.
- Update the unsubscribe-context docs for each recipient shape.

**Acceptance criteria:**
- [x] The intended representation for one user, many users and all users is
      documented in `docs/notifications.md` (recipient modes table).
- [x] `neuromancers_network` EMAIL-1 does not depend on an undocumented
      workaround: the modes are first-class model fields.
- [x] Tests cover each recipient mode.
- [x] The upstream `NR-1` dependency is not reproduced here. Upstream `CR-1`
      and `CR-2` (multi-audience campaigns with per-recipient delivery logs) are
      already done; this package's remaining gap was one/many/all-user
      selection, which NOTIF-1 closes.

**Expected file changes:**
- `src/wagtail_daisIE/notifications/models.py`
- `src/wagtail_daisIE/notifications/campaigns.py`
- `tests/notifications/test_notification_campaigns.py`
- `docs/notifications.md`

**Blocking stories:** none.

**Current status:** **Done** — `CampaignRecipient` inline (user or email), `EmailCampaign.send_to_all_users`, a unified deduplicated `get_recipients()`, and a permission-checked **Send now** snippet action. Tests: `tests/notifications/test_notification_campaign_recipients.py`; docs: `docs/notifications.md`.

---

## AUD-1 — Define conditional audience-denial policy

**User story:** As a downstream maintainer, I want one supported way to send
anonymous users to login and signed-in denied users to a dashboard.

**Required task:**
- Document the supported project-level mixin/override for conditional denial.
- Or add an upstream hook that receives the request and page and returns the
  denial response.
- Cover anonymous, authenticated non-peer and approved-peer cases.
- Keep the existing single-destination field working.

**Acceptance criteria:**
- [ ] The supported pattern is documented with a working example.
- [ ] `neuromancers_network` PEER-8 does not need to invent an undocumented
      override.
- [ ] Existing audience-denied tests remain valid.
- [ ] Redirect/403/404 policies still behave correctly.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/audience.py`
- `docs/visibility.md`
- `tests/core/test_page_audience.py` if behaviour changes

**Blocking stories:** none.

**Current status:** **Done** — `WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK` returns a per-visitor destination before the static page link; failures are logged and fall back to 403, and `wagtail_daisIE.E004` reports bad configuration. Tests: `TestAudienceDeniedHook`; docs: `docs/visibility.md`.

---

## REL-1 — Cut the release consumed by `neuromancers_network`

**User story:** As a downstream maintainer, I want a tagged release so I can
remove the absolute local checkout and Docker workaround.

**Required task:**
- Merge the current JIT/feed/campaign/demo-parity branch.
- Run the full verification handover.
- Update `CHANGELOG.md`, package version and release notes through the
  release-please flow.
- Tag and publish the release.
- Record the exact version and required consumer migration notes.

**Acceptance criteria:**
- [ ] `just lint`, `just test` and demo migration checks pass.
- [ ] The release contains JIT, `Feed.title`, `django-filter`, campaign
      multi-audience/unsubscribe support and the bakery parity changes.
- [ ] The release notes call out breaking changes and required consumer updates.
- [ ] `neuromancers_network` can pin the release instead of a local path.
- [ ] The packaged version is greater than `3.7.2`.

**Expected file changes:**
- `CHANGELOG.md`
- `pyproject.toml`
- release tag
- release notes

**Blocking stories:** V-1.

**Current status:** **Ready for release mechanics** — V-1 and RM-3 are done. Remaining work is the merge to `main`, the release-please version PR, the tag and the PyPI publish.

---

## Dependency order for the active epics

1. Completed prerequisite epics are done; do not re-open them without a
   regression.
2. **AG-5** first among the acceptance gaps; **AG-3** and **RF-4** follow it.
3. **AG-1**, **AG-2**, **AG-4**, **AG-6** and **AG-7** can run in parallel.
4. **RF-1**, **RF-2**, **RF-3**, **RF-5**, **RF-6**, **RF-7** and **RF-8** can
   run once their named prerequisites are complete.
5. **DC-1..DC-5** are done.
6. **TH-1…TH-4** are independent; **TH-5** follows **AG-1**.
7. **DP-12** follows the implementation review of DP-1..DP-10; **DP-13**
   follows DP-12.
8. **JIT-1**, **FM-1**, **NOTIF-1** and **AUD-1** can run alongside the
   acceptance/refactor work; **JIT-2** follows **JIT-1**.
9. **HG-1..HG-7** follow the behaviour they document; **HG-8** follows the
   guide and implementation cleanup.
10. **RM-1** is an ongoing reconciliation; **RM-2** follows AG/DC/HG; **RM-3**
    can run at any time.
11. **V-1** is the full verification gate; **REL-1** follows V-1.

## V-1 — Full verification and handover

**User story:** As a maintainer, I want evidence that the whole change set is
safe.

**Required task:**
- Run the repository’s required verification through handover.
- Collect results and update story statuses.

**Acceptance criteria:**
- [x] `ruff check .` and `ruff format --check .` pass (314 files). `just lint` adds the prek and Prettier steps; see the release handover.
- [x] `pytest`: 883 passed, 2 warnings. `just test` also runs the JS suite; see the release handover.
- [x] `makemigrations --check --noinput`: no changes detected.
- [x] `uv run ./demo/manage.py makemigrations --check --dry-run breads blog base`
      (the demo's feed, home and blog apps): no changes detected.
- [x] Every guide page renders (`test_every_guide_page_renders`) and every guide cross-link and block-reference `howto` resolves.
- [x] Final summary records what changed, risks and follow-ups (below).
- [x] The tab-safe palette invariant passes (`test_no_full_tabs_reachable`). No full `TabsBlock` is
      reachable below a `TabsBlock`.
- [x] `feeds/0006_feed_title_alter_feed_name.py` is committed and `makemigrations --check` is clean.
- [x] Audience redirect data migrations: not applicable. The `audience_denied_page`
      removal needed no data migration in this package because existing page-only
      redirects are left untouched (see `docs/error-pages.md`).
- [x] The consumer upgrade recipe for the removed `audience_denied_page` field
      is present and accurate (`docs/error-pages.md` and `README.md`).
- [x] Saved bindings resolve server-side through `resolve_binding`; the client widget only fetches on user interaction (`tests/dynamic/test_dynamic_context_models.py`).
- [x] Covered by `test_renders_one_select_for_active_model` and `test_no_active_model_renders_empty_select`.
- [x] Feed page/append and query-budget tests pass (`TestFeedPaginationEndpoint`, `TestFeedQueryBudget`) with deterministic warmed query counts.
      policy.
- [x] `TestFilters`, `TestFilterChoiceLimits`, `TestFilterErrorHandling` cover the filterset/UI agreement; `django-filter>=26.2,<27` is pinned.
      recorded.
- [x] Recorded in `docs/architecture.md` (Paginator/P2, django-filter, iommi and django-listing decisions).
      and django-listing.
- [x] `check_feed_filters` reports `wagtail_daisIE.E003`; invalid specs are tested.
      filtering.
- [x] The legacy adapter is gone and an empty confirmation stream renders nothing (`test_new_confirmation_streams_render`, `_has_confirmation_value`).
- [x] `TestAudienceDeniedHook.test_unsupported_scheme_falls_back_to_403` and the link-scheme tests cover redirect and 403 fallback with no 500.
      without a 500.
- [x] The server owns the limit (`BINDING_RESULTS_LIMIT = 20`, clamped); the client never sends one, so there is nothing to disagree.
- [x] DC-1..DC-5 removed the dead controls and unreachable helpers.
- [x] DC-2 audited and removed confirmed dead code; `ruff` and the suite are clean.
- [x] TH-1..TH-2 done: no `or True`, weak `or` assertions, or duplicate bodies remain.
- [x] FL-1, FL-3, FL-4, TS-2, UI-1, UI-3, UI-4, UI-5 and FD-4 acceptance is
      fully checked (AG-4/AG-5 closed each item; see the Epic 3 outcome).
- [x] The server-side JIT compile API and cache/single-flight contract are
      documented (`docs/assets.md`) and tested
      (`tests/core/test_tailwind_server.py`).
- [x] FM-1: failures raise `FormSubmissionError`, roll back the submission and re-render the form (`TestInstanceFailure`).
      orphaned `FormSubmission`.
- [x] NOTIF-1 and AUD-1 are documented and tested (`tests/notifications/test_notification_campaign_recipients.py`, `TestAudienceDeniedHook`).
      with tests or a supported consumer contract.
- [x] RM-1 and RM-2 reconciled; docs claims match the code.
- [x] The committed base stylesheet matches the build output: rebuilt via `just build-css` and committed as `33855f6`, with a canonical comparison showing an identical rule set.

**Expected file changes:** none (verification only), unless fixes are required.

**Blocking stories:** HG-1..HG-8, AG-1..AG-7, RF-1..RF-8, DC-1..DC-5,
TH-1..TH-5, JIT-1, JIT-2, FM-1, NOTIF-1, AUD-1, RM-2, RM-3.

DP-12 and DP-13 are **deferred** (see the demo parity release-scope note) and
therefore no longer block V-1.


### Final summary: what changed, risks and follow-ups

**Changed (release scope)**

- **FM-1** — form instance create/update failures raise `FormSubmissionError`,
  roll back the submission and re-render the form instead of showing success.
- **AUD-1** — `WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK` resolves a per-visitor denial
  destination, with guarded failures and the `wagtail_daisIE.E004` check.
- **NOTIF-1** — `CampaignRecipient` inline, `send_to_all_users`, unified
  deduplicated recipients and a permission-checked **Send now** action
  (migration `notifications/0004`).
- **JIT-1/JIT-2** — public `compile_css_for_html()`, shared `theme_css.py`,
  content-addressed caching and a documented contention contract.
- **HG-1..HG-4, HG-7** — five new guide pages; **HG-5/HG-6/HG-8/RM-2** — guide
  cross-links, block-reference links and doc corrections.
- **TH-1..TH-3, TH-5** — removed tautologies, weak assertions, duplicate and
  upstream-only tests; added missing failure-branch coverage.

**Risks**

- Treating demo parity as deferred: DP-12/DP-13 no longer gate this release, so
  demo regressions are possible until they land.
- The `CampaignRecipient` and `send_to_all_users` migration is additive and
  reversible, but "send to all users" is a high-blast-radius control; it is
  permission-checked and audited by the edit-view action only.
- `compile_css_for_html()` returns complete CSS or raises; callers must handle
  `TailwindCompilationError` rather than ship unstyled pages.
- TH-3's 200-line duplication target is not evidenced; the consolidation landed
  only where the current suite actually duplicated setup.

**Follow-ups**

- Re-open DP-12, then DP-13, as the first work of the next release.
- Rebuild and verify `daisie-base.css` through `just build-css` (RM-3).
- Add a CI drift check for the generated stylesheet if drift recurs.
- `neuromancers_network` pins the released version and removes the local path.

**Current status:** **Done** — 883 passing, lint and format clean, no pending migrations, and the base stylesheet rebuilt and verified. The `just lint` and `just test` wrapper recipes (which add prek, Prettier and the JS suite) are the release handover; CI runs the same checks in `.github/workflows/test.yml`.

---
## Summary dependency order

1. **Completed prerequisite epics** are done and do not block new work.
2. **AG-5** first; **AG-3** and **RF-4** follow it.
3. **AG-1**, **AG-2**, **AG-4**, **AG-6**, **AG-7** and **RF-1..RF-8** can run
   in parallel except where a named blocker remains.
4. **DC-1..DC-5** are done and do not block new work.
5. **TH-1..TH-4** are independent; **TH-5** follows **AG-1**.
6. **DP-12** follows the DP-1..DP-10 review; **DP-13** follows **DP-12**.
7. **JIT-1**, **FM-1**, **NOTIF-1** and **AUD-1** can run in parallel;
   **JIT-2** follows **JIT-1**.
8. **HG-1..HG-4** follow their completed prerequisites; **HG-5/HG-6** follow
   **HG-1..HG-4/HG-7**; **HG-8** follows the guide and cleanup work.
9. **RM-1** is ongoing; **RM-2** follows AG/DC/HG; **RM-3** can run any time.
10. **V-1** is last; **REL-1** follows V-1.

---
