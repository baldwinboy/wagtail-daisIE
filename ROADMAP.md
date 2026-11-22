# ROADMAP — Design inheritance, action components, and editor guide

## How to read this roadmap

Each story records:

- **Required task** — the implementation outcome.
- **Acceptance criteria** — testable conditions for “done”.
- **Expected file changes** — likely files; add/remove as implementation proves necessary.
- **Blocking stories** — must complete first.
- **Current status** — `Ready`, `Blocked`, or `Not started`.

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

---

# Epic 1 — Design inheritance and menu isolation

**Outcome:** page defaults remain global, but a block’s own design no longer
cascades into descendants. Menus are isolated from page design, and menu item
defaults stop at the top-level item/trigger.

## DI-1 — Stop parent design cascading

**User story:** As an editor, I want a block’s design to style that block only,
so that nested cards, fields and components do not duplicate the parent’s
padding, background or border.

**Required task:**
- In `ThemedBlock.get_context`, keep the page category channel in `block_css`.
- Remove the write-back of the category channel (`context[key] = channel + own`).
- Explicitly blank `menu_default_css` and `menu_default_style` for descendants
  after computing the current block’s `block_css`/`block_style`.
- Update the `ThemedBlock` docstring and design-system docs.

**Acceptance criteria:**
- [x] Page `container_css`/`text_css`/`button_css`/`media_css` still reach every
      block of that category.
- [x] A nested block does not receive the parent block’s own design classes.
- [x] A menu item’s `item_design` applies to the top-level item only.
- [x] Existing tests are updated to the new inheritance contract.
- [x] A regression test covers “parent design does not cascade, page channel does”.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/design.py`
- `tests/core/test_page_design.py`
- `tests/blocks/test_blocks.py`
- `docs/design-system.md`
- `docs/architecture.md`
- `AGENTS.md`

**Blocking stories:** none.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## DI-2 — Isolate menus from page design

**User story:** As a site builder, I want menus to use their own theme, container
design and item defaults, not the current page’s default design.

**Required task:**
- In `menu_block.html`, clear `container_css`, `text_css`, `button_css` and
  `media_css` for the menu render while preserving request/context values.
- Confirm the menu preview and live rendering agree.

**Acceptance criteria:**
- [x] Page default design classes do not appear on menu items or menu branding.
- [x] Menu theme, `menu_design` and `item_design` still work.
- [x] Horizontal, vertical, footer, sidebar, navbar, megamenu and dock layouts
      are covered by tests.

**Expected file changes:**
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/menu_block.html`
- `tests/menus/test_menu_design.py`

**Blocking stories:** DI-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## DI-3 — Isolate branding and render it in every menu layout

**User story:** As an editor, I want menu branding to be independent of menu
items and available in every menu layout.

**Required task:**
- In `MenuBranding.get_context`, clear `menu_default_css`/`menu_default_style`
  before calling `super()`.
- Add branding to `horizontal_menu.html`, `vertical_menu.html` and `dock.html`,
  matching the existing navbar/footer/sidebar/megamenu placement before items.
- Ensure branding markup is valid for each container (`li` for list layouts).

**Acceptance criteria:**
- [x] Branding ignores page design and `item_design` padding/background/typography.
- [x] Branding appears exactly once in every layout that supports it.
- [x] Branding tests cover all `MENU_LAYOUT_CHOICES`.
- [x] Wordmark and logo keep their own designs and accessible labels.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/menu_items.py`
- `src/wagtail_daisIE/blocks/media.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/horizontal_menu.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/vertical_menu.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/dock.html`
- `tests/menus/test_menu_design.py`
- `tests/dynamic/test_dynamic_values.py`

**Blocking stories:** DI-1, DI-2.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## DI-4 — Render LinkList design and unify top-level menu links

**User story:** As an editor, I want top-level menu links and megamenu triggers
to share the same default link styling, while nested link lists use their own
container design.

**Required task:**
- Keep the megamenu trigger as `<button type="button">`.
- Apply `item_design` plus the heading’s own design to the trigger root.
- Add the shared `link link-hover` contract to the trigger.
- Add `daisie_design_css` / `daisie_design_style` template tags for own-design-only.
- Apply `LinkListBlock.design` (classes and background style) to the megamenu
  submenu panel.
- Render nested links with menu defaults cleared so they use their own design.
- Remove the explicit `menu_default_css` forwarding in `list.html`.
- Verify native button chrome; add only a scoped reset that does not override
  editor spacing/background/border.

**Acceptance criteria:**
- [x] A plain top-level link and a `link_list` trigger receive the same item
      default class contract and `link link-hover`.
- [x] A `link_list` trigger is still a button and keeps `popovertarget`.
- [x] The submenu panel renders the LinkList design classes/style.
- [x] Nested links do not receive `item_design`.
- [x] `LinkListBlock.design` still renders on normal list layouts.
- [x] Regression tests assert trigger classes, submenu design, and nested-link isolation.

**Expected file changes:**
- `src/wagtail_daisIE/templatetags/wagtail_daisIE_tags.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/megamenu.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/list.html`
- `tests/menus/test_menu_design.py`
- `docs/menus.md`
- `AGENTS.md`

**Blocking stories:** DI-1, DI-2.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## DI-5 — Remove inherited CSS from the Action block wrapper

**User story:** As an editor, I want an action button inside a card or section to
use its own button design, not the surrounding container’s CSS.

**Required task:**
- Blank inherited `block_css`/`block_style` in `ActionBlock.get_context`, or
  remove their use from `action_button.html`.
- Keep the nested `ActionButtonBlock` design and menu item defaults intact.

**Acceptance criteria:**
- [x] The outer action `<form>` no longer renders parent padding/background/border.
- [x] The nested button still renders its own design.
- [x] Test covers an Action block inside a Card/Section context.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `tests/dynamic/test_action_blocks.py`
- `docs/data-components.md`
- `AGENTS.md`

**Blocking stories:** DI-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## DI-6 — Add Action form container design and field fallback

**User story:** As an editor, I want to style the action form wrapper separately
from its fields, and have fields use their own design or the page default.

**Required task:**
- Add `container_design = SpacedDesignBlock(required=False)` to `ActionFormBlock`.
- Apply `form_css`/`form_style` to the `<form>` only.
- Do not push the form design into `container_css`.
- Ensure fields get page `container_css` plus their own design.
- Add the form design field to the settings form layout.

**Acceptance criteria:**
- [x] `container_design` renders on the form and nowhere else.
- [x] Fields with no design fall back to the page container channel.
- [x] Fields never receive an ancestor card/tab/fieldset design.
- [x] Tests cover form design, own field design and page default fallback.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_form.html`
- `tests/dynamic/test_action_blocks.py`
- `docs/data-components.md`
- `AGENTS.md`

**Blocking stories:** DI-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## DI-7 — Audit remaining container inheritance

**User story:** As a maintainer, I want evidence that tabs, reusable blocks and
calendar events follow the new inheritance rule.

**Required task:**
- Add regression tests for:
  - tab-panel children do not inherit the tab-strip `design`;
  - `panel_design` still applies to the panel;
  - reusable content does not inherit the reusable wrapper design;
  - calendar event content does not inherit the calendar wrapper design.
- Update tests/docs that previously asserted the old cascade.

**Acceptance criteria:**
- [x] The tests above exist and pass.
- [x] Docs no longer claim block design cascades to descendants.
- [x] Any intentional exception is documented with a test.

**Expected file changes:**
- `tests/core/test_page_design.py`
- `tests/blocks/test_blocks.py`
- `tests/feeds/test_data_components.py`
- `docs/design-system.md`
- `docs/architecture.md`

**Blocking stories:** DI-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

# Epic 2 — Action button behaviour

**Outcome:** action buttons render their configured dialog/alert only when
configured, support design of the dialog, and work in clickable cards and
icon-only contexts.

## AB-1 — Convert confirmations to optional one-item streams

**User story:** As an editor, I do not want an empty confirmation dialog forced
onto every action button.

**Required task:**
- Convert `ActionButtonBlock.confirm` to a one-item `StreamBlock`
  (`required=False`, `max_num=1`).
- Convert `ActionBlock.confirmation` and `ActionFormBlock.confirmation` to
  one-item `StreamBlock`s.
- Add `to_python` adapters accepting legacy confirmation dicts.
- Render only when the stream has an item.

**Acceptance criteria:**
- [x] No configured dialog → no modal and a direct submit button.
- [x] No configured alert → no hidden message values and no alert.
- [x] Legacy dict values render correctly and normalize on save.
- [x] New stream values render correctly.
- [x] No data migration required; old data remains readable.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_button.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_button_inner.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_form.html`
- `tests/dynamic/test_action_blocks.py`
- `docs/data-components.md`

**Blocking stories:** none.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## AB-2 — Render and design the pre-submit dialog in all modes

**User story:** As an editor, I want a configured confirmation dialog to render
consistently, including when the action button makes a whole card clickable.

**Required task:**
- Extract the dialog into `action_confirm_dialog.html`.
- Include it from normal and `stretch_to_parent` branches.
- In clickable-card mode, make the overlay open the dialog instead of submitting.
- Add `panel_design`, `confirm_appearance` and `cancel_appearance` to
  `ActionConfirmBlock`.
- Apply panel classes/background style and button appearance.
- Add dialog accessibility attributes.

**Acceptance criteria:**
- [x] Configured dialog renders title/text/confirm label.
- [x] Dialog renders in normal and clickable-card modes.
- [x] Dialog design classes/style appear on `.modal-box`.
- [x] Confirm/cancel buttons use their configured appearance.
- [x] Cancel closes without submitting.
- [x] Empty confirm stream renders no dialog.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_button_inner.html`
- new `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_confirm_dialog.html`
- `tests/dynamic/test_action_blocks.py`
- `docs/data-components.md`

**Blocking stories:** AB-1, DI-5.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## AB-3 — Render post-submit alert values and remove the silent fallback

**User story:** As an editor, I want the post-submit alert to show exactly the
text, icon and styles I configured, and no alert when I configured none.

**Required task:**
- Read the first item of the confirmation stream in `_confirmation_context`.
- Render hidden `daisie_message*` inputs only when confirmation is configured.
- Remove the unconditional “Saved” fallback from `action_form_status.html`.
- Add an alert-level fallback class when no colour/style/direction is set.
- Verify plain POST + messages and htmx inline paths use the same values.

**Acceptance criteria:**
- [x] Configured text/icon/colour/style/direction reach messages and the inline fragment.
- [x] No configured confirmation produces no alert.
- [x] Alert classes are allowlisted and escaped.
- [x] Action form inline/reload/navigate behaviours still work.
- [x] Tests cover configured and unconfigured paths.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/views.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_form_status.html`
- `tests/dynamic/test_action_blocks.py`
- `docs/htmx.md`
- `docs/data-components.md`

**Blocking stories:** AB-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## AB-4 — Restore icon-only action links/buttons and labels

**User story:** As an editor, I want an action button or menu link with an icon
and no text to show the icon and remain accessible.

**Required task:**
- Add an optional accessible label to `LabelLinkBlock`/`ButtonBlock`.
- Render icon-only controls with `inline-flex items-center justify-center`.
- Add `aria-label` when visible text is empty.
- Keep decorative icons hidden from assistive technology.
- Add a regression test for an icon with empty text.

**Acceptance criteria:**
- [x] Icon-only menu links/buttons render the SVG and an accessible label.
- [x] Text + icon rendering is unchanged.
- [x] Tests cover empty text, icon only and icon + text.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/link.py`
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/link.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/button.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_button_inner.html`
- `tests/blocks/test_blocks.py`
- `tests/menus/test_menu_design.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/accessibility.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/buttons-and-actions.html`

**Blocking stories:** AB-2.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

# Epic 3 — Action form behaviour and presets

**Outcome:** action forms can be configured by developers, editor fields are
optional overrides, and checkbox/toggle fields lay out predictably.

## AF-1 — Make fields optional and add the action field schema

**User story:** As a developer, I want to define an action’s fields in settings
so editors do not have to recreate them.

**Required task:**
- Set `ActionFormBlock.fields.required = False`.
- Add optional `fields` to `WAGTAIL_DAISIE_ACTIONS` entries.
- Add `get_action_fields(key)` in `dynamic/actions.py`.
- Define supported types and per-type keys.
- Add a system check for malformed field specs.

**Acceptance criteria:**
- [x] An action form with no editor fields and no config fields is valid.
- [x] Config fields are returned in declaration order.
- [x] Unsupported types/duplicate names/missing options are reported by `checks`.
- [x] Existing action configs without `fields` still work.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/actions.py`
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/checks.py`
- `tests/dynamic/test_action_blocks.py`
- `tests/core/test_checks.py`
- `docs/data-components.md`

**Blocking stories:** none.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## AF-2 — Render preset fields and match editor overrides

**User story:** As an editor, I want configured fields to appear automatically,
and to style or relabel them with matching editor fields.

**Required task:**
- In `ActionFormBlock.get_context`, resolve config fields and editor fields.
- Render config fields through the existing input block classes with stable IDs.
- Editor fields with matching `Field name` override the preset field.
- Preserve config order; missing editor fields fall back to presets.
- Render a vertical, `w-full` field stack.

**Acceptance criteria:**
- [x] No editor fields + config fields → preset fields render.
- [x] Matching editor field → editor design/label/help is used.
- [x] Partial overrides leave the remaining preset fields rendered.
- [x] No config fields + editor fields → current behaviour preserved.
- [x] Neither → button-only form.
- [x] Preset checkbox fields do not overlap.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_form.html`
- `tests/dynamic/test_action_blocks.py`
- `docs/data-components.md`

**Blocking stories:** AF-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## AF-3 — Validate editor overrides against the action contract

**User story:** As a developer, I want invalid editor overrides rejected so the
submitted field contract cannot drift.

**Required task:**
- Add `ActionFormBlock.clean()` validation:
  - unique editor names;
  - editor names exist in config when config fields are present;
  - editor block type compatible with config type;
  - config `name`, `type` and `required` authoritative.
- Surface clear validation messages in the admin.

**Acceptance criteria:**
- [x] Unknown, duplicate, unnamed and type-mismatched fields fail validation.
- [x] Valid partial overrides save.
- [x] Config-only and editor-only forms save.
- [x] Tests cover every validation branch.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `tests/dynamic/test_action_blocks.py`
- `docs/data-components.md`

**Blocking stories:** AF-1, AF-2.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## AF-4 — Checkbox/toggle helper text and overlap

**User story:** As an editor, I want helper text below checkbox/toggle labels by
default, with control over placement and design.

**Required task:**
- Add `helper_position` and optional helper typography design to
  `CheckboxBlock` and `ToggleBlock`.
- Introduce a shared helper-text partial.
- Use `label-text-alt`/`text-sm` rather than the `label` wrapper class.
- Ensure wrappers are `w-full` and label rows use `items-start`.
- Apply the same layout to preset action fields.

**Acceptance criteria:**
- [x] Default helper text appears below the checkbox/toggle label.
- [x] `above` and `inline` positions work.
- [x] Helper design classes render.
- [x] Multiple checkbox fields stack without overlap in an action form.
- [x] Tests assert markup/classes for each position.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/inputs.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/inputs/checkbox.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/inputs/toggle.html`
- new shared helper-text template
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/action_form.html`
- `tests/blocks/test_feedback_input_blocks.py`
- `tests/dynamic/test_action_blocks.py`
- `docs/forms.md`

**Blocking stories:** none (preset rendering consumes it in AF-2).

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## AF-5 — Regression-test after-submit behaviours and uploads

**User story:** As a maintainer, I want confidence that action forms still work
with and without htmx, including file uploads and preset fields.

**Required task:**
- Add regression tests for inline, reload and navigate behaviours.
- Test plain POST fallback and messages.
- Test file upload/autocomplete fields in action forms.
- Test multiple action forms on one page/in tabs.

**Acceptance criteria:**
- [x] Each behaviour is covered for htmx and non-htmx requests.
- [x] File uploads reach the handler.
- [x] Multiple forms do not cross-post or share status areas.
- [x] Tests use the configured confirmation values.

**Expected file changes:**
- `tests/dynamic/test_action_blocks.py`
- `tests/dynamic/test_action_views.py` (new if needed)
- `docs/htmx.md`
- `docs/data-components.md`

**Blocking stories:** AF-2, AB-3.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

# Epic 4 — Form field layout management

**Outcome:** admins can control the internal layout of every form field,
especially a single checkbox and a list of checkboxes. The implementation
reuses the existing layout and design primitives instead of adding a parallel
layout system.

## Design approach (SOLID / DRY / KISS / YAGNI)

- **Single responsibility:** a new `FieldLayoutBlock` describes placement only;
  existing `DesignBlock`/`SpacedDesignBlock` continue to describe the field
  container, typography, spacing, size and overflow. Templates render the
  resulting class strings.
- **DRY:** reuse `LayoutBlock` (row/column/grid, columns, wrap, justify, align,
  gap, responsive), `LayoutItemDesignBlock` (item width, margin, order,
  align-self, grid spans), `BlockSizeBlock` (size, min/max, overflow) and the
  existing `build_design_css` pipeline. Do not introduce a second layout
  vocabulary.
- **Open/closed:** one `FieldLayoutMixin` exposes part CSS and visibility flags
  to every input template. New field types adopt the mixin without changing the
  renderer.
- **KISS:** editors choose a high-level `placement` (`auto`, `start`, `middle`,
  `end`, `grid`) and visibility; advanced item/grid controls live in a collapsed
  “Advanced layout” group.
- **YAGNI:** do not add a new `CheckboxGroupBlock` initially. A `Fieldset`
  containing `Checkbox` blocks already represents a multiple-checkbox list;
  `RadioBlock` already represents an internal option list. Add a dedicated
  group block only if real editing feedback shows the fieldset is insufficient.
- **Accessibility:** “visually hidden” uses `sr-only` and remains focusable;
  “hidden” omits the part. If the input is visually hidden, the label remains
  clickable; if the label is hidden, the input needs an accessible name.

## FL-1 — Add shared field layout primitives

**User story:** As a maintainer, I want one reusable field-layout vocabulary so
every form field can arrange its parts consistently.

**Required task:**
- Add `FIELD_PART_PLACEMENT_CHOICES` (`auto`, `start`, `middle`, `end`, `grid`).
- Add `FieldPartLayoutBlock`:
  - `visibility`: shown / visually hidden / hidden;
  - `placement`;
  - `max_lines` for label/help text clamping;
  - advanced `item = LayoutItemDesignBlock(required=False)`.
- Add `FieldLayoutBlock`:
  - `layout = LayoutBlock()`;
  - `input`, `label`, `help`, `error = FieldPartLayoutBlock()`;
  - `options = FieldGroupLayoutBlock(required=False)` for grouped choices.
- Add `FieldGroupLayoutBlock`: `layout = LayoutBlock()` plus
  `size = BlockSizeBlock()` for spacing, scroll and clamp of a multi-option group.
- Add `FieldOptionLayoutBlock`: `input`/`label` part layouts for internal option
  lists (radio options).
- Add `FieldLayoutMixin` and pure builders in
  `base_blocks/field_layout.py`, using `build_design_css` and
  `build_layout_item_css`.
- Define defaults: row → input start, label middle, help end; column → label
  start, input middle, help end; grid → auto-placement with editor spans.

**Acceptance criteria:**
- [x] A field can be row, column or grid.
- [x] Each part can be shown, visually hidden, hidden, or placed start/middle/end.
- [x] Grid placement supports column/row start and span plus justify/align self.
- [x] `max_lines` emits `line-clamp-*` for label/help.
- [x] Group layout and option layout emit row/column/grid, gap, alignment, size,
      overflow and scroll classes.
- [x] Unit tests cover builders and default placement per layout.
- [x] No new CSS framework or arbitrary style field is introduced.

**Expected file changes:**
- new `src/wagtail_daisIE/base_blocks/field_layout.py`
- `src/wagtail_daisIE/base_blocks/__init__.py`
- `src/wagtail_daisIE/base_blocks/layout_design.py` (grid start choices, if added there)
- `src/wagtail_daisIE/base_blocks/css.py`
- `src/wagtail_daisIE/choices/layout_item.py`
- tests for field-layout builders and layout-item CSS

**Blocking stories:** DI-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## FL-2 — Add full layout control to a single Checkbox and Toggle

**User story:** As an editor, I want to place the checkbox input, its label and
its help text independently, so I can build row, column and grid checkbox
layouts without overlap.

**Required task:**
- Add `field_layout = FieldLayoutBlock(required=False)` to `CheckboxBlock` and
  `ToggleBlock`.
- Apply the shared `FieldLayoutMixin` context.
- Update `checkbox.html`/`toggle.html` to render input, label and help wrappers
  using the layout classes and visibility flags.
- Use `sr-only` for visually hidden input; keep the label clickable.
- If the label is hidden, expose/require an accessible label on the input.
- Reuse the AF-4 helper-text partial; helper text no longer uses `label` as its
  wrapper class.
- Add `field_layout` to the settings form layout under a “Field layout” group.

**Acceptance criteria:**
- [x] Input at start/middle/end of a row works.
- [x] Label at start/middle/end of a row works.
- [x] Help text at start/middle/end of a row works.
- [x] Column defaults put the label top, input middle, help bottom.
- [x] Each part can be visually hidden or omitted.
- [x] Grid layout honours column/row start, span, justify/align.
- [x] Spacing, alignment, size, max lines and overflow/scroll are configurable
      via the existing layout/design controls.
- [x] Multiple checkbox fields stack or grid without overlap.
- [x] Accessibility tests cover hidden input/label combinations.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/inputs.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/inputs/checkbox.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/inputs/toggle.html`
- shared helper-text partial from AF-4
- `tests/blocks/test_feedback_input_blocks.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** FL-1, AF-4.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## FL-3 — Add group and option layout for multiple checkboxes and radios

**User story:** As an editor, I want a list of checkboxes or radio options to be
a row, column or grid, with each option's input and label laid out predictably.

**Required task:**
- Add `group_layout = FieldGroupLayoutBlock(required=False)` to `FieldsetBlock`.
  Apply it to the wrapper around its child fields.
- Add `group_layout = FieldGroupLayoutBlock(required=False)` to `RadioBlock`.
- Add `option_layout = FieldOptionLayoutBlock(required=False)` to `RadioBlock`
  for each option's input/label.
- For multiple checkboxes, use a `Fieldset` with `group_layout`; each
  `CheckboxBlock` keeps its own `field_layout`.
- Add a collapsed “Choice layout” settings group to the fieldset and radio forms.
- Document that a fieldset is the standard multiple-checkbox group; do not add a
  new block type yet.

**Acceptance criteria:**
- [x] A fieldset of checkboxes can render as row, column or grid.
- [x] Each checkbox in the group retains its own input/label/help layout.
- [x] Radio options can render as row, column or grid.
- [x] Radio option input/label placement is configurable.
- [x] Group spacing, wrapping, justify, align, gap, size and overflow render.
- [x] Tests cover row/column/grid groups and option layouts.
- [x] No new `CheckboxGroupBlock` is introduced.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/inputs.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/inputs/fieldset.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/inputs/radio.html`
- `tests/blocks/test_feedback_input_blocks.py`
- `docs/forms.md`

**Blocking stories:** FL-1, FL-2.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## FL-4 — Apply field layout to every block input

**User story:** As an editor, I want the same input/label/help layout controls on
every form field, not just checkboxes.

**Required task:**
- Add `field_layout` to `InputBlock`, `TextareaBlock`, `SelectBlock`,
  `RangeBlock`, `RatingBlock`, `FileInputBlock` and
  `AutocompleteSelectMultipleBlock`.
- Apply `FieldLayoutMixin` and update each template to use the shared part
  wrappers/classes.
- Keep existing `design`, colour and size presets working.
- Add `field_layout` to each settings form layout.

**Acceptance criteria:**
- [x] Every input template uses the shared field-part context.
- [x] Row/column/grid part placement works for each field type.
- [x] Existing inputs render unchanged when `field_layout` is empty.
- [x] File/autocomplete tray and item designs still work.
- [x] Tests cover at least input, textarea, select, range and file.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/inputs.py`
- all `templates/wagtail_daisIE/blocks/inputs/*.html`
- `tests/blocks/test_feedback_input_blocks.py`
- `tests/blocks/test_input_widget_design.py`

**Blocking stories:** FL-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## FL-5 — Add field layout to standard form pages

**User story:** As an admin, I want standard form-page fields to offer the same
layout control as action-form fields.

**Required task:**
- Add a `field_layout` StreamField to `DaisieFormField` using
  `FieldLayoutBlock` (model change + migration).
- Expose the computed part/group/option classes through `DaisieFormBuilder`
  and the field’s rendered attributes.
- Update `forms/form_field.html` and choice-field rendering to use the shared
  layout wrappers.
- Extend `ChoiceOptionsDesignBlock`/form-page choice handling to support
  group and option layout consistently with FL-3.
- Provide a migration and handover note.

**Acceptance criteria:**
- [x] Form-page checkbox/radio fields support single-field and group layout.
- [x] All form-page field types support part visibility/placement.
- [x] Existing fields with no layout render unchanged.
- [x] Migration is generated and `makemigrations --check` passes.
- [x] Tests cover a checkbox, a radio group and a text input.

**Expected file changes:**
- `src/wagtail_daisIE/forms/fields.py`
- `src/wagtail_daisIE/forms/builder.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/forms/form_field.html`
- `src/wagtail_daisIE/forms/migrations/<new migration>.py`
- `tests/forms/test_form_pages.py`
- `docs/forms.md`

**Blocking stories:** FL-1, FL-3, FL-4.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## FL-6 — Apply field layout to action forms and preset fields

**User story:** As an editor, I want action-form fields and developer-preset
fields to use the same layout controls as standard fields.

**Required task:**
- Add `fields_layout = FieldGroupLayoutBlock(required=False)` to
  `ActionFormBlock` for arranging the whole field list.
- Ensure preset fields rendered from action config use `FieldLayoutBlock`
  defaults and accept layout configuration.
- Allow a preset checkbox group (`type: checkbox_group` or equivalent) only if
  the Fieldset approach cannot represent it; otherwise render multiple preset
  checkboxes with group layout.
- Reuse the FL-2/FL-3 templates; do not create a parallel preset renderer.
- Add tests for preset checkbox fields in row/column/grid.

**Acceptance criteria:**
- [x] Action-form fields can be stacked, rowed or gridded.
- [x] Preset fields honour layout config/defaults.
- [x] Multiple preset checkboxes do not overlap.
- [x] Editor overrides keep layout/design control.
- [x] No duplicate checkbox markup exists.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/dynamic/actions.py`
- preset/action form templates
- `tests/dynamic/test_action_blocks.py`
- `docs/data-components.md`

**Blocking stories:** AF-2, FL-2, FL-3.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

# Epic 5 — Toggles and switches

**Outcome:** Toggle and Swap controls are documented and regression-tested for
form and visibility use.

## TS-1 — Audit Toggle/Swap visibility controls

**User story:** As a maintainer, I want explicit tests for switch scopes,
duplicate keys and default states.

**Required task:**
- Add tests for Toggle and Swap controllers controlling target blocks.
- Test default on/off states.
- Test key scope: page, feed item, calendar event, menu.
- Test duplicate key rejection.
- Test combination with context conditions.
- Add or update accessibility coverage for `role="switch"`.

**Acceptance criteria:**
- [x] Toggle and Swap both control matching targets.
- [x] Keys are scoped and case-sensitive.
- [x] Duplicate keys fail validation.
- [x] Context condition + switch combination behaves as documented.
- [x] Tests cover the `:has()` fallback contract where practical.

**Expected file changes:**
- `tests/blocks/test_visibility.py` (new if absent)
- `tests/menus/test_menu_design.py`
- `tests/feeds/test_data_components.py`
- `docs/visibility.md`

**Blocking stories:** DI-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## TS-2 — Toggle/Swap helper and design consistency

**User story:** As an editor, I want Toggle and Swap controls to have clear,
consistent labels, helper text and design options.

**Required task:**
- Verify Toggle helper text uses the AF-4 shared partial.
- Verify Swap on/off text and design render consistently.
- Add missing help text or labels in the block form layouts where unclear.
- Add tests for Toggle design/helper and Swap design.

**Acceptance criteria:**
- [x] Toggle form field and visibility-control use are documented in help text.
- [x] Swap on/off text and logic key/state are covered by tests.
- [x] Design classes/styles render on both controls.
- [x] No duplicate helper-text markup remains.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/inputs.py`
- `src/wagtail_daisIE/blocks/layout_components.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/inputs/toggle.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/layout/swap.html`
- `tests/blocks/test_feedback_input_blocks.py`
- `docs/visibility.md`

**Blocking stories:** AF-4, TS-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

# Epic 6 — Editor guide amendments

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

**Blocking stories:** DI-5, AB-1, AB-2, AB-3, AB-4.

**Current status:** Not started — **Blocked by DI-5, AB-1, AB-2, AB-3, AB-4**.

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

**Blocking stories:** DI-6, AB-1, AB-3, AF-1, AF-2, AF-3, AF-4, AF-5, FL-6.

**Current status:** Not started — **Blocked by the action-form and field-layout implementation stories**.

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

**Blocking stories:** AF-4, FL-2, TS-1, TS-2.

**Current status:** Not started — **Blocked by AF-4, FL-2, TS-1, TS-2**.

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

**Blocking stories:** TS-1, TS-2.

**Current status:** Not started — **Blocked by TS-1, TS-2**.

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

**Current status:** Not started — **Blocked by HG-1..HG-4, HG-7**.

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

**Current status:** Not started — **Blocked by HG-1..HG-4, HG-7**.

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

**Blocking stories:** FL-2, FL-3, FL-4, FL-5, FL-6.

**Current status:** Not started — **Blocked by FL-2..FL-6**.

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

**Blocking stories:** all implementation stories that change behaviour.

**Current status:** Not started — **Blocked by implementation**.

---

# Epic 7 — Tab-safe layout capability

**Outcome:** Admins can compose page-grade layout inside a tab panel — full rows, columns and grids, layout items, and feeds/actions with precise sizing — while the static block graph guarantees a full `TabsBlock` can never appear below another `TabsBlock`.

## TAB-1 — Add tab-safe layout components and expand tab content

**User story:** As an editor, I want full row/column/grid layout and layout-item precision inside a tab panel, so I can place content, feeds and actions exactly where I need them.

**Required task:**
- Add `TabLayoutStreamBlock`, `TabLayoutContainerContentStreamBlock` and `TabContentStreamBlock` palette wiring.
- Add `TabLayoutItemBlock`, `TabRowBlock`, `TabColumnBlock` and `TabGridBlock` as tab-safe variants of the existing layout blocks.
- Add `_tab_layout`, `_tab_layout_container_content` and `_tab_content` palette builders.
- Make `TabContentStreamBlock` use the `tab_content` palette.
- Keep every key currently available in tab content; the new palette must be a superset of the existing `layout` palette.
- Map the new palette keys to the tab-safe classes:
  - `layout_item` → `TabLayoutItemBlock`
  - `row` → `TabRowBlock`
  - `column` → `TabColumnBlock`
  - `grid` → `TabGridBlock`
- Keep `feed`, `action`, `action_form`, `autocomplete` and `tabs_inline` available.
- Do not add full `card`, `list`, `stack`, `aura`, `indicator`, `drawer` or `hero` variants in this story.
- Ensure the existing `row.html`, `column.html`, `grid.html` and `layout_item.html` templates work with the tab-safe block types.

**Acceptance criteria:**
- [x] Every existing tab content key remains selectable.
- [x] Full `row`, `column`, `grid` and `layout_item` are selectable inside a tab.
- [x] A feed or action can be placed inside a `TabLayoutItemBlock` and inside a tab row/column/grid with precision.
- [x] `layout_item` design controls work inside tab layouts, including grid spans in a tab grid.
- [x] Tab row/column/grid use the dedicated tab-safe classes, not the generic full layout classes.
- [x] `tabs_inline` remains available; full `tabs` is not added.
- [x] No migration is generated by the palette or new block classes.
- [x] Rendering tests cover a tab containing a full row with a layout item, plus a feed or action placement.
- [x] `just lint` and `just test` pass.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/layout.py`
- `src/wagtail_daisIE/blocks/stream.py`
- `src/wagtail_daisIE/blocks/palettes.py`
- new/updated `tests/blocks/test_tabs.py`
- `tests/core/test_compact_blocks.py`

**Blocking stories:** none.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## TAB-2 — Guard and document the no-nested-full-tabs invariant

**User story:** As a maintainer, I want an automated guard so a future palette change cannot make a full `TabsBlock` a descendant of another `TabsBlock`.

**Required task:**
- Add a palette guard that rejects a direct full `tabs` entry in the tab palette graph.
- Add a recursive test that walks the tab palettes and every reachable child block, asserting that no exact `TabsBlock` instance is reachable.
- Explicitly allow `TabsInlineBlock` (`tabs_inline`) as the safe nested-tab option.
- Document the dedicated tab-safe layout family and the invariant.
- Update the editor help page for Tabs with the new composition options.

**Acceptance criteria:**
- [x] The recursive guard fails if a full `TabsBlock` is injected into any tab palette or tab-safe layout component.
- [x] `TabsInlineBlock` remains reachable and allowed.
- [x] The test covers `TabContentStreamBlock`, `TabLayoutItemBlock`, `TabRowBlock`, `TabColumnBlock` and `TabGridBlock`.
- [x] Docs explain that tab content uses tab-safe layout variants and that full `TabsBlock` must never be added to them.
- [x] `docs/block-palettes.md`, `docs/architecture.md`, `docs/extending.md`, `AGENTS.md` and the Tabs help page match the implemented behaviour.
- [x] `just lint` and `just test` pass.

**Expected file changes:**
- `tests/blocks/test_tabs.py`
- `src/wagtail_daisIE/blocks/palettes.py` (guard, if not added in TAB-1)
- `docs/block-palettes.md`
- `docs/architecture.md`
- `docs/extending.md`
- `AGENTS.md`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/layout-blocks.html`

**Blocking stories:** TAB-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

# Epic 8 — Feed display titles

**Outcome:** Feeds have a friendly CMS display title separate from their unique internal name, so admins no longer have to use slug-like names for display.

## FT-1 — Add a separate feed display title

**User story:** As an admin, I want a friendly display title for a feed, so the CMS and snippet chooser show a human-readable name without forcing me to use a slug-like internal name.

**Required task:**
- Add `title` to `Feed` as a non-unique, optional display field.
- Keep `name` as the required unique internal identifier.
- Make `Feed.__str__` return `self.title or self.name`.
- Show `title` and `name` in the feed snippet list.
- Add both `title` and `name` to the feed snippet search fields.
- Put the `title` panel first and label `name` as the internal name.
- Seed demo feeds with a title.
- Add a migration for the new field.
- Update the feed documentation and help page.

**Acceptance criteria:**
- [x] `title` is optional and not unique; `name` remains required and unique.
- [x] `__str__` returns the title when set and falls back to the internal name when blank.
- [x] Existing feeds with no title still display and can be selected.
- [x] The snippet list and chooser show the display title.
- [x] Searching by title or internal name works.
- [x] The migration applies cleanly and `makemigrations --check --noinput` passes.
- [x] Tests cover title display, fallback and duplicate titles.
- [x] `docs/data-components.md`, the Feeds help page and the README data-components section describe both fields.
- [x] `just lint` and `just test` pass.

**Expected file changes:**
- `src/wagtail_daisIE/feeds/models.py`
- `src/wagtail_daisIE/feeds/view_sets.py`
- `src/wagtail_daisIE/feeds/migrations/<new migration>.py`
- `demo/blog/management/commands/load_initial_data.py`
- `tests/feeds/test_data_components.py`
- `docs/data-components.md`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/feeds.html`
- `README.md`

**Blocking stories:** none.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

# Epic 9 — Link-destination audience redirects

**Outcome:** Audience-denied pages can redirect to the same destination types as buttons — page, URL/path, dynamic URL, document, email or phone — and the legacy page-only field is cleanly removed.

## AR-1 — Add link destination support for audience redirects

**User story:** As an admin, I want to choose any link destination for an audience-denied redirect, so the behaviour matches the destinations I can configure on buttons.

**Required task:**
- Add `audience_denied_destination` to `StyledPageMixin` as a `StreamField` using `LinkDestinationBlock` directly as the top-level block.
- Change the denial choice label from “Redirect to a page” to “Redirect to a link”.
- Add `get_audience_denied_url(request)` using `link_url()` with request/page context and `get_daisie_context()` when available.
- Keep a temporary fallback to `audience_denied_page` until AR-2 removes the legacy field.
- Update `audience_denied_response()` to redirect when the destination resolves and otherwise fall back to the 403 page; `404` behaviour is unchanged.
- Generate the `AddField` migrations for `demo/home` and `demo/blog` via handover.

**Acceptance criteria:**
- [x] A page destination redirects to the page URL.
- [x] An external URL or absolute path redirects correctly.
- [x] A dynamic URL resolves using the page’s Daisie context.
- [x] Document, email and phone destinations redirect correctly.
- [x] An empty or unresolvable destination falls back to the 403 page.
- [x] The 404 behaviour is unchanged.
- [x] Existing page-only redirects still work through the temporary legacy fallback. *(Superseded by AR-2, which removes the fallback.)*
- [x] Tests cover every destination type, dynamic context and fallback.
- [x] The `AddField` migrations are generated and applied cleanly.
- [x] `just lint` and `just test` pass.

**Expected file changes:**
- `src/wagtail_daisIE/pages.py`
- `src/wagtail_daisIE/base_blocks/audience.py`
- `tests/core/test_page_audience.py`
- `demo/home/migrations/<add field>.py`
- `demo/blog/migrations/<add field>.py`

**Blocking stories:** none.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`. AR-1’s temporary legacy fallback was subsequently
removed by AR-2.

---

## AR-2 — Migrate page redirects and remove the legacy field

**User story:** As a maintainer, I want existing page redirects preserved while the page-only field is removed, so the final model has one link destination field and no deprecated fallback.

**Required task:**
- Remove `audience_denied_page` from `StyledPageMixin`, its panels and `PageAudienceMixin`.
- Remove the temporary legacy fallback from `get_audience_denied_url`.
- Generate the `AddField` + `RemoveField` migrations after the field change.
- Update page audience tests to remove legacy-fallback coverage.
- Update the audience and error-page docs to describe the new field and clean removal.
- Document that this is a breaking change: existing page-only redirects are not
  migrated automatically; admins must re-select the target in the new
  **Redirect link** field after upgrading. No compatibility data migration is
  provided (approved breaking change).

**Acceptance criteria:**
- [x] `audience_denied_page` no longer exists on the model, in the admin, or in runtime code.
- [x] No legacy fallback remains.
- [x] `makemigrations --check --noinput` passes.
- [x] Tests use only the new field and cover the raw stream shape.
- [x] Page audience, form page and detail page redirect paths are covered.
- [x] The breaking change is documented in the audience/error-page docs and README.
- [x] `just lint` and `just test` pass.

**Expected file changes:**
- `src/wagtail_daisIE/pages.py`
- `src/wagtail_daisIE/base_blocks/audience.py`
- `demo/home/migrations/<data migration>.py`
- `demo/home/migrations/<remove field>.py`
- `demo/blog/migrations/<data migration>.py`
- `demo/blog/migrations/<remove field>.py`
- `tests/core/test_page_audience.py`
- `docs/error-pages.md`
- `docs/context-models.md`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/audiences.html`
- `README.md`

**Blocking stories:** AR-1, plus explicit approval for the hand-written data migrations required by `AGENTS.md` §7.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.


---

# Epic 10 — Context model admin performance

**Outcome:** context-model metadata and search have one scoped implementation;
saved bindings render with zero background requests; and model-field selection
no longer renders one control per configured model.

## UI-1 — Centralise context-model querysets and bounded search

**User story:** As a maintainer, I want one scoped queryset/search path for
context models, so the binding UI and feeds cannot drift in filtering, eager
loading or safe search fields.

**Required task:**
- Add a shared `dynamic/querysets.py` with:
  - `base_queryset(config, request=None, page=None)`, applying the configured
    `queryset`, `select_related` and `prefetch_related`.
  - `search_queryset(queryset, config, query, limit)`, using configured
    `search_fields`.
- Add optional `search_fields` to `WAGTAIL_DAISIE_CONTEXT_MODELS` and
  `ContextModel`; support a string or iterable.
- Define a safe fallback set (`title`, `name`, `slug`, `label`) that only uses
  fields present on the model; never search password-like fields.
- Replace the duplicated `base_queryset` implementations in
  `dynamic/feeds.py` and `dynamic/resolvers.py` with the shared helper.
- Replace the broad `TypeError` fallback for callable querysets with signature
  inspection.
- Replace blanket exception swallowing in filter/search resolution with
  specific exceptions and structured warnings.

**Acceptance criteria:**
- [x] Feed queries and binding search both honour the configured queryset,
      `select_related` and `prefetch_related`.
- [x] A callable queryset works with `(request, page)` and with no arguments.
- [x] Search uses configured fields; fallback fields are only used when
      present; password-like fields are never searched.
- [x] Invalid filter/search configuration is logged without hiding
      programming errors.
- [x] No database access occurs at import time.
- [x] Regression tests cover scoping, eager loading, fallback fields and
      callable signatures.

**Expected file changes:**
- new `src/wagtail_daisIE/dynamic/querysets.py`
- `src/wagtail_daisIE/dynamic/registry.py`
- `src/wagtail_daisIE/dynamic/resolvers.py`
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/views.py`
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/feeds/test_data_components.py`
- `docs/context-models.md`

**Blocking stories:** none.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## UI-2 — Cache context-model metadata and split runtime/help state

**User story:** As an admin, I want context-model help and block metadata to be
built once and sent only where needed, so every admin page does not rebuild
field documentation it will not use.

**Required task:**
- Cache `field_docs`, `form_fields`, `help_fields` and `examples` on
  `ContextModel`; invalidate them through `reset_context_models()`.
- Split `get_context_models_state()` into:
  - runtime state used by `block_controllers.js`: keys, labels, model paths,
    modes and `fields`;
  - help state: `helpFields`, `examples` and source summaries, used only by the
    binding form and panels.
- Inject only runtime state through `register_context_models_js`.
- Update `FeedContextModelHelpPanel` and `FormModelFieldsHelpPanel` to use the
  cached help state and render full field/example detail only for the active
  model.
- Limit help examples to 4–6 per model.

**Acceptance criteria:**
- [x] Building runtime state performs no database queries.
- [x] The global admin script contains runtime fields only, not full help
      tables/examples.
- [x] `reset_context_models()` invalidates every metadata cache.
- [x] Feed and form help panels still show the active model’s fields/examples.
- [x] Inactive model help does not render large hidden tables.
- [x] Tests cover cache invalidation, query-free metadata and the split payload.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/registry.py`
- `src/wagtail_daisIE/dynamic/panels.py`
- `src/wagtail_daisIE/forms/panels.py`
- `src/wagtail_daisIE/wagtail_hooks.py`
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/feeds/test_data_components.py`

**Blocking stories:** UI-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## UI-3 — Render saved context bindings with zero background requests

**User story:** As an editor, I want a saved binding to show its selected
instance immediately when I open the editor, without the page firing a request
for every configured model.

**Required task:**
- Add a custom `ContextBindingValueBlock`/widget and telepath adapter whose
  form state is `{id, title, edit_url}`.
- Override `ContextBindingBlock.get_form_state()` to resolve the saved instance
  through the shared queryset helper and supply that state.
- Render the saved title/edit link server-side through the widget; use a small
  JS widget class for initial state, `setState`, `getValue` and `getState`.
- Remove `load@window->w-swap#submitLazy` from all binding forms.
- Keep the inline search forms for changing the value; update the display and
  hidden value when a result is clicked.
- Clear the stale value/display when the context-model `key` changes.
- Render a safe “missing” state when the saved object no longer exists or is
  outside the configured queryset.
- Cache resolved labels per request by `(model, pk)` if several bindings are
  present.

**Acceptance criteria:**
- [x] Opening an edit page with saved bindings makes zero binding XHRs.
- [x] The saved title/edit link renders on initial load.
- [x] A newly added binding renders blank.
- [x] Changing the model clears the previous model’s selection.
- [x] A deleted or out-of-scope instance renders safely and fails validation on
      save.
- [x] No `load@window` binding action remains in the form template.
- [x] Tests cover saved, new, deleted and out-of-scope values plus key changes.
- [x] Telepath/StreamField tests cover newly added blocks.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/blocks.py`
- new `src/wagtail_daisIE/dynamic/widgets.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/admin/context_binding_form.html`
- new widget JS under `src/wagtail_daisIE/static/wagtail_daisIE/js/`
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/core/test_widgets.py`

**Blocking stories:** UI-1, UI-2.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## UI-4 — Harden and bound inline binding search

**User story:** As an editor, I want binding search to be fast, scoped and
permission-safe, without unnecessary display/current round-trips.

**Required task:**
- Reduce `binding_results` to the search path; remove `selected` and `current`
  display modes if the zero-XHR widget makes them unused.
- Protect the endpoint with `require_admin_access`.
- Use the shared queryset/search helper; apply configured `search_fields`,
  `select_related` and `prefetch_related`.
- Require at least 2 characters and cap results at 20 (hard maximum 50).
- Increase the client wait value to ~250 ms.
- Remove the `current` hidden input and display-sync glue no longer needed.
- Ensure invalid selectors and unknown/out-of-scope instances are rejected or
  return an empty response without a 500.

**Acceptance criteria:**
- [x] Staff without admin access cannot query the endpoint.
- [x] One-character searches make no database query.
- [x] Results are capped and scoped to the configured queryset.
- [x] Search is debounced at ~250 ms.
- [x] Removed display modes have no orphaned template/JS code.
- [x] Tests cover permission, scoping, minimum length, cap, invalid selectors
      and deleted instances.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/views.py`
- `src/wagtail_daisIE/dynamic/blocks.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/admin/context_binding_form.html`
- `src/wagtail_daisIE/templates/wagtail_daisIE/admin/binding_results.html`
- `tests/dynamic/test_dynamic_context_models.py`

**Blocking stories:** UI-1, UI-3.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## UI-5 — Optimise `ModelFieldSelect`

**User story:** As a form-page editor, I want the model-field selector to show
one useful control, not one hidden select per configured model.

**Required task:**
- Render one `<select>` server-side for the active model.
- Add a small JS controller that repopulates it from the cached runtime state
  when `instance_model` changes.
- Preserve the current value when it exists in the new model’s fields;
  otherwise reset to the empty option.
- Reuse `config.form_fields()` from the metadata cache.
- Remove per-model hidden/disabled selects and the per-select `w-rules` wiring.
- Document that without JS only the active model’s fields are selectable; the
  control still submits a real field name.

**Acceptance criteria:**
- [x] One select is rendered per form field input, not one per model.
- [x] The active model’s options match `form_fields()`.
- [x] Changing the model repopulates options and preserves a valid value.
- [x] The runtime payload is reused; no new endpoint is added.
- [x] Tests cover active options, model changes, value preservation and the
      absence of per-model duplicate selects.

**Expected file changes:**
- `src/wagtail_daisIE/forms/fields.py`
- new `src/wagtail_daisIE/static/wagtail_daisIE/js/model_field_select.js`
- `tests/forms/test_form_pages.py`
- `docs/forms.md`

**Blocking stories:** UI-2.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

# Epic 11 — Feed rendering and filtering performance

**Outcome:** feeds use a standard Paginator/Page model, Load More appends only
new items, large choice sets are bounded, and filter parsing is maintained by
`django-filter` instead of bespoke code.

## FD-1 — Use Paginator pages and append-only Load More

**User story:** As a visitor, I want Load More to append the next page while the
feed keeps a normal page/previous/next model, so earlier items are not
re-rendered.

**Required task:**
- Use `Paginator`/`Page` as the feed loader.
- Implement `CountlessPaginator` by default:
  - fetch `page_size + 1` rows;
  - derive `has_next` from the extra row;
  - return a `Page` subclass without calling `count`/`num_pages`.
- Fall back to stock `Paginator` only if the subclass is rejected; in that case
  record the one-count-per-request behaviour in the story evidence.
- Replace `limit`/`offset` rendering with `?page=N`.
- Keep `limit`/`offset` as deprecated aliases for one release.
- Load More requests `page.next_page_number()`, appends only new items to the
  items container, and updates next/previous controls out-of-band.
- Hide the previous control in the Load More UI while keeping a real previous
  link in the DOM for no-JS.
- Reset to page 1 on filter/layout changes.
- Define the `total` policy: no total under `CountlessPaginator`; stock
  `Paginator` may retain `data-daisie-feed-total`. Document the chosen policy.

**Acceptance criteria:**
- [x] Initial page and next page use the Paginator/Page API.
- [x] Load More appends only new items; previous items are not re-rendered.
- [x] Previous is hidden by the UI but available without JS.
- [x] Filter/layout changes reset to page 1.
- [x] `CountlessPaginator` makes no count query; stock fallback makes exactly
      one count query per request, recorded in tests.
- [x] Invalid, empty and huge page values are handled safely.
- [x] No duplicate items appear after repeated Load More requests.
- [x] Legacy `limit`/`offset` aliases are tested or removed with a documented
      breaking change.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/views.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/feed_body.html`
- new page/fragment template under
  `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/`
- `tests/feeds/test_data_components.py`
- `docs/data-components.md`

**Blocking stories:** UI-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.

---

## FD-2 — Bound filter choices and deduplicate filter work

**User story:** As a visitor, I want filter controls to stay responsive even
when a feed has large choice lists, without repeated resolution work.

**Required task:**
- Add optional `choice_limit` per filter: default 100; autocomplete default 20.
- Always include currently selected values even when outside the first limit.
- For long autocomplete lists, add remote search to the existing autocomplete
  controller rather than rendering every option twice.
- Resolve each filter’s choices once per request; pass the result to both
  `resolve_order()` and `build_filters()`.
- Compute the filter menu, submit CSS, layout CSS and filter panel CSS once in
  `render_feed()`.
- Remove duplicate `build_filter_menu()`/`build_design_css()` calls.

**Acceptance criteria:**
- [x] Choice rendering is bounded by `choice_limit`.
- [x] Selected values are always present and labelled.
- [x] Long autocomplete filters search remotely instead of rendering all
      options.
- [x] Sort choices are resolved once per request.
- [x] Filter menu/CSS work is computed once.
- [x] Tests cover caps, selected-value inclusion, large autocomplete lists and
      duplicate-resolution regressions.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/views.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/data/feed_filter.html`
- `src/wagtail_daisIE/static/wagtail_daisIE/js/daisyui_autocomplete.js`
- `tests/feeds/test_data_components.py`
- `docs/data-components.md`

**Blocking stories:** FD-1.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.
---

## FD-3 — Adopt django-filter for standard feed filters

**User story:** As a maintainer, I want standard filter parsing and validation
maintained upstream, so this repository only owns the feed-specific UI and
configuration.

**Required task:**
- Add `django-filter>=26.2,<27` as a direct dependency and regenerate
  `uv.lock` through handover; do not hand-edit the lock file.
- Add `dynamic/filters.py` with a cached dynamic `FilterSet` per context-model
  filter set.
- Preserve current URL parameter names:
  - `filter_<key>` for choice, multi-choice, boolean and date;
  - `filter_<key>_from`/`_to` for date ranges;
  - `filter_<key>_min`/`_max` for numeric ranges;
  - `feed_search` for search;
  - custom `query` callables as `Filter.method` implementations.
- Keep `resolve_order()` for sort filters; do not add iommi’s
  Query/OrderingFilter.
- Build `build_filters()` from the same normalised filter definitions and bound
  form state; remove the manual `_apply_one` parser once parity is proven.
- Record the iommi comparison and the decision not to adopt it for feeds.
- Record the `django-listing` licence/fit rejection.

**Acceptance criteria:**
- [x] All existing filter tests pass unchanged.
- [x] Invalid values behave like the existing implementation.
- [x] Custom `query` filters still work with `(queryset, params, key)`.
- [x] Sort filters still work through `resolve_order()`.
- [x] Query count does not increase relative to the manual parser.
- [x] No new database migrations are generated.
- [x] The dependency and lock update are applied through handover.
- [x] Docs describe django-filter as the standard filter engine and iommi as
      assessed but not adopted.

**Expected file changes:**
- `pyproject.toml`
- `uv.lock` (handover only)
- new `src/wagtail_daisIE/dynamic/filters.py`
- `src/wagtail_daisIE/dynamic/feeds.py`
- `tests/feeds/test_data_components.py`
- `docs/data-components.md`
- `docs/architecture.md`

**Blocking stories:** UI-1, FD-2, plus dependency approval.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.
---

## FD-4 — Prove feed query budgets and document package decisions

**User story:** As a maintainer, I want evidence that feed rendering is bounded
at each page load and that the build-vs-package decisions are recorded for
future work.

**Required task:**
- Add query-count tests for initial render, append requests and filter changes.
- Add an N+1 regression test with an item relation and the configured
  `select_related`/`prefetch_related`.
- Keep Feed editor help rendering to the active model and limit examples.
- Update `docs/data-components.md`, `docs/context-models.md`,
  `docs/architecture.md` and `README.md` for:
  - page-based feed URLs;
  - zero-XHR context bindings;
  - `search_fields` and `choice_limit`;
  - the Paginator/P2 decision;
  - `django-filter` adoption;
  - iommi and `django-listing` rejection reasons.
- Update the Feeds help page with the new Load More/previous behaviour.

**Acceptance criteria:**
- [x] Append query count does not grow with already-loaded items.
- [x] A tested feed item relation produces no N+1 queries.
- [x] Feed editor help renders full detail only for the active model.
- [x] Docs describe only implemented behaviour and all package decisions.
- [x] Help guide links/pages render in the existing admin guide tests.
- [x] No stale cumulative `limit`/`offset` claims remain.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/panels.py`
- `tests/feeds/test_data_components.py`
- `docs/data-components.md`
- `docs/context-models.md`
- `docs/architecture.md`
- `README.md`
- `src/wagtail_daisIE/templates/wagtail_daisIE/help/pages/feeds.html`

**Blocking stories:** FD-1, FD-3.

**Current status:** **Done** — verified by `just lint`, `just test` and
`makemigrations --check`.
---

# Epic 12 — Verification

## V-1 — Full verification and handover

**User story:** As a maintainer, I want evidence that the whole change set is
safe.

**Required task:**
- Run the repository’s required verification through handover.
- Collect results and update story statuses.

**Acceptance criteria:**
- [ ] `just lint` passes.
- [ ] `just test` passes.
- [ ] `uv run ./demo/manage.py makemigrations --check --noinput` passes.
- [ ] `uv run ./demo/manage.py makemigrations --check --noinput` passes for the
      feed, home and blog apps.
- [ ] Any changed help guide page renders in the admin test.
- [ ] Final summary records what changed, risks and follow-ups.
- [ ] The tab-safe palette invariant test passes and no full `TabsBlock` is
      reachable below a `TabsBlock`.
- [ ] Feed title migration applies cleanly.
- [ ] Audience redirect data migrations preserve existing page destinations.
- [ ] The consumer upgrade recipe for the removed `audience_denied_page` field
      is present and accurate.
- [ ] Context bindings render saved selections with zero binding XHRs.
- [ ] `ModelFieldSelect` renders one select per field input, not one per model.
- [ ] Feed page/append tests show no duplicate items and the documented count
      policy.
- [ ] `django-filter` parity tests pass and the dependency/lock update is
      recorded.
- [ ] Package decision documentation covers Paginator/P2, django-filter, iommi
      and django-listing.
- [ ] Invalid feed filter configuration is reported and cannot silently disable
      filtering.
- [ ] An empty confirmation renders no dialog or alert.
- [ ] Every accepted link destination scheme redirects or falls back to 403
      without a 500.
- [ ] Binding-search limits agree between client and server.
- [ ] No inert editor control or write-only contextvar remains.
- [ ] No confirmed dead module, symbol, template or setting remains.
- [ ] Tautological and duplicate tests are removed.
- [ ] FL-1, FL-3, FL-4, TS-2, UI-1, UI-3, UI-4, UI-5 and FD-4 acceptance is
      fully checked.
- [ ] Roadmap and docs match implemented behaviour.
- [ ] The committed base stylesheet matches the build output.

**Expected file changes:** none (verification only), unless fixes are required.

**Blocking stories:** DI-1..DI-7, AB-1..AB-4, AF-1..AF-5, FL-1..FL-6,
TS-1..TS-2, HG-1..HG-8, TAB-1, TAB-2, FT-1, AR-1, AR-2,
UI-1..UI-5, FD-1..FD-4, CH-1..CH-6, AG-1..AG-7, RF-1..RF-8,
DC-1..DC-5, TH-1..TH-5, RM-1..RM-3.

**Current status:** Not started — **Blocked by all stories**.

---

## Summary dependency order

1. **DI-1** is the foundation for all inheritance and field-layout stories.
2. **AF-1 / AB-1 / FL-1** can start in parallel with DI-1.
3. **DI-2..DI-7** proceed once DI-1 is done.
4. **AB-2..AB-4** and **AF-2..AF-5** proceed after their bases.
5. **FL-2** follows FL-1 and AF-4; **FL-3** follows FL-2; **FL-4** follows FL-1;
   **FL-5** follows FL-1/FL-3/FL-4; **FL-6** follows AF-2/FL-2/FL-3.
6. **TS-1/TS-2** proceed after DI-1 and AF-4.
7. **HG-1..HG-4** are written only after the corresponding behaviour is final.
8. **HG-7** (field layout guide) follows FL-2..FL-6; **HG-5/HG-6** follow the
   guide pages; **HG-8** follows implementation.
9. **TAB-1**, **FT-1** and **AR-1** can start in parallel with the existing ready stories.
10. **TAB-2** follows **TAB-1**.
11. **AR-2** follows **AR-1** and the migration-exception approval.
12. **UI-1** is the shared query/search foundation; **UI-2** follows UI-1.
13. **UI-3** follows UI-1/UI-2; **UI-4** follows UI-1/UI-3;
    **UI-5** follows UI-2.
14. **FD-1** follows UI-1; **FD-2** follows FD-1; **FD-3** follows UI-1/FD-2;
    **FD-4** follows FD-1/FD-3.
15. **Epics 15–20** (correctness, acceptance gaps, refactors, dead code, test
    hygiene and reconciliation) run after the existing implementation epics;
    see their dependency order at the end of the roadmap.
16. **V-1** last.

---

# Epic 13 — Campaign recipient and unsubscribe context

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| CR-1 | Allow one campaign to target multiple audiences | Not started | — |
| CR-2 | Expose per-recipient unsubscribe context to email templates | Not started | — |

## CR-1 — Allow one campaign to target multiple audiences

**User story:** As an admin, I want one campaign to target one or many audiences, so that
one-time messages can reach selected audiences without duplicating campaigns.

**Required task:**
- Change `EmailCampaign.audience` from a single foreign key to a multi-audience relation
  while preserving the existing field/migration compatibility.
- Resolve recipients by unioning audiences and deduplicating users/emails.
- Update the admin form, validation and tests.
- Keep single-audience campaigns working.

**Acceptance criteria:**
- [ ] A campaign can target one or many audiences.
- [ ] Recipients are deduplicated.
- [ ] Existing single-audience campaigns still send.
- [ ] Migration preserves existing audience links.
- [ ] Tests cover one, many, overlapping and empty audiences.

**Expected file changes:**
- `src/wagtail_daisIE/notifications/models.py`
- `src/wagtail_daisIE/notifications/migrations/`
- `src/wagtail_daisIE/notifications/view_sets.py`
- `tests/notifications/test_campaigns.py`

**Blocking stories:** none.

**Current status:** Not started — requested by neuromancers_network EMAIL-1.

---

## CR-2 — Expose per-recipient unsubscribe context to email templates

**User story:** As an admin, I want email templates to include a recipient-specific
unsubscribe link, so that compliance links work for every recipient, including bare
email addresses.

**Required task:**
- Add a documented per-recipient context provider/hook to campaign and bridge sending.
- Merge the returned values into the template context as `unsubscribe_url` by default.
- Keep sending safe when the provider is missing or returns no value.
- Document the hook and its expected return shape.

**Acceptance criteria:**
- [ ] Campaign emails can expose `unsubscribe_url`.
- [ ] Bridge emails can expose `unsubscribe_url`.
- [ ] Bare email recipients work.
- [ ] Missing providers render an empty value.
- [ ] Tests cover campaign and bridge sending.

**Expected file changes:**
- `src/wagtail_daisIE/notifications/campaigns.py`
- `src/wagtail_daisIE/notifications/bridges.py`
- `src/wagtail_daisIE/notifications/rendering.py`
- `src/wagtail_daisIE/notifications/placeholders.py`
- `docs/notifications.md`

**Blocking stories:** none.

**Current status:** Not started — requested by neuromancers_network BRAND-3/EMAIL-1.

---

## Summary dependency order (neuromancers_network requests)

1. **CR-1** and **CR-2** can start in parallel.
2. Both are prerequisites only for optional many-audience and unsubscribe-token features.
3. No other wagtail_daisIE changes are required for the neuromancers_network product
   alignment epic.

---

# Epic 14 — Bakery demo content parity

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
| DP-1 | Expand bakery fixture and media | Ready | — |
| DP-2 | Add standard Contact form and bread metadata | Ready | — |
| DP-3 | Refactor loader to native blocks and idempotent upserts | Blocked | DP-1, DP-2 |
| DP-4 | Seed Home, navigation, footer and site identity | Blocked | DP-3 |
| DP-5 | Seed Breads index and detail pages | Blocked | DP-3 |
| DP-6 | Seed Blog index and posts with full content | Blocked | DP-3 |
| DP-7 | Seed Locations index and detail pages | Blocked | DP-3 |
| DP-8 | Seed Recipes index and detail pages | Blocked | DP-3 |
| DP-9 | Seed Gallery, About and Contact Us | Blocked | DP-3 |
| DP-10 | Apply body column layout and body-driven templates | Blocked | DP-4..DP-9 |
| DP-11 | Unify user-controlled theme across Wagtail and allauth | Blocked | DP-3 |
| DP-12 | Add demo parity tests and documentation | Blocked | DP-10, DP-11 |
| DP-13 | Verify and hand over demo parity | Blocked | DP-12 |

---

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

**Current status:** Ready.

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

**Current status:** Ready.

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

**Current status:** Blocked by DP-1 and DP-2.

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

**Current status:** Blocked by DP-3.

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

**Current status:** Blocked by DP-3.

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

**Current status:** Blocked by DP-3.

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

**Current status:** Blocked by DP-3.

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

**Current status:** Blocked by DP-3.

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

**Current status:** Blocked by DP-3.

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

**Current status:** Blocked by DP-4..DP-9.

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
- [ ] With no cookie, `/` and `/accounts/login/` render `bakery`.
- [ ] With `daisie_theme=dark`, `/` and `/accounts/login/` render `dark`.
- [ ] All seeded Wagtail pages use `page_theme=bakery`.
- [ ] The navbar toggle can switch to dark and back to the default theme.
- [ ] localStorage and the `daisie_theme` cookie stay in sync.
- [ ] Existing databases update the default theme on load.
- [ ] Theme changes persist across navigation and allauth pages.

**Expected file changes:**
- `demo/blog/management/commands/load_initial_data.py`
- `src/wagtail_daisIE/static/wagtail_daisIE/js/theme_persistence.js`
- `src/wagtail_daisIE/templates/wagtail_daisIE/blocks/navbar_theme_toggle.html`
- `tests/js/theme_persistence.test.mjs`
- `demo/home/tests.py`
- `docs/allauth.md` (only if behaviour documentation changes)

**Blocking stories:** DP-3.

**Current status:** Blocked by DP-3.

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

**Blocking stories:** DP-10, DP-11.

**Current status:** Blocked by DP-10 and DP-11.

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

**Current status:** Blocked by DP-12.

---

# Epic 15 — Correctness hardening

**Outcome:** misconfiguration fails fast, confirmations cannot render empty,
redirects accept every stored URL scheme, binding-search limits agree, and the
remaining broad exception paths are narrowed.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| CH-1 | Fail fast on invalid feed filters and accept autocomplete filters | Ready | — |
| CH-2 | Detect an empty saved confirmation as “no confirmation” | Ready | — |
| CH-3 | Harden audience-denied redirect construction and schemes | Ready | — |
| CH-4 | Bound and centralise model-autocomplete block options | Ready | — |
| CH-5 | Narrow exception handling in resolution, pagination, forms and campaigns | Ready | — |
| CH-6 | Align binding-search limits and remove redundant endpoint guards | Ready | — |

---

## CH-1 — Fail fast on invalid feed filters and accept autocomplete filters

**User story:** As a maintainer, I want invalid feed filter configuration to be
reported and isolated, so one bad filter cannot silently disable every filter in
a feed.

**Required task:**
- Reject or normalise `type: "autocomplete"` in `dynamic/filters.py`; treat it as
  `choice` with `autocomplete: true`, matching the documented configuration.
- Validate each filter spec in `checks.py`: supported type, existing model field,
  existing search fields, positive `choice_limit`, and `query` callables
  resolving to callables.
- Validate filter specs when building the cached `FilterSet`; skip only the
  invalid filter with a structured warning, never drop the whole filterset.
- Narrow `apply_queryset_filters` so unexpected `FieldError` is surfaced with the
  filter name instead of silently returning an unfiltered queryset.
- Add regression tests for a missing field, `type: autocomplete`, unknown type,
  invalid request value, and one-invalid-one-valid filter configuration.

**Acceptance criteria:**
- [ ] A filter spec with an unknown type or missing field is reported by a system
      check.
- [ ] `type: autocomplete` filters the queryset exactly like `type: choice` with
      `autocomplete: true`.
- [ ] One invalid filter spec does not disable the remaining valid filters.
- [ ] Invalid user input only skips the affected filter and logs a warning naming
      it.
- [ ] No configured filter can silently become a no-op.
- [ ] Tests cover every branch above.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/filters.py`
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/checks.py`
- `tests/core/test_checks.py`
- `tests/feeds/test_data_components.py`
- `docs/data-components.md`

**Blocking stories:** none.

**Current status:** **Ready**.

---

## CH-2 — Detect an empty saved confirmation as “no confirmation”

**User story:** As an editor, I want a confirmation I added but left blank to
behave like no confirmation, so an empty dialog is never rendered.

**Required task:**
- Replace `bool(confirm_value)` with the existing meaningful-value test used by
  `_legacy_stream_value`.
- Reuse one helper for stream, dict and legacy confirmation shapes.
- Add a regression test for a one-item stream whose fields are all empty, in both
  action button and action form paths.
- Keep the genuine “configured dialog/alert” cases unchanged.

**Acceptance criteria:**
- [ ] A one-item stream of empty confirmation fields renders no dialog and no
      alert values.
- [ ] A populated confirmation still renders title, body, buttons and alert
      values.
- [ ] Legacy empty confirmation dicts still render nothing.
- [ ] Tests cover button and form paths.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** none.

**Current status:** **Ready**.

---

## CH-3 — Harden audience-denied redirect construction and schemes

**User story:** As an admin, I want every destination the link block accepts to
redirect without a server error.

**Required task:**
- Move `_AudienceDeniedRedirect` to module scope.
- Align `allowed_schemes` with `URLOrAbsolutePathField`/Wagtail’s URL validator
  (include `ftps`, drop the redundant empty scheme).
- Return the 403 page when the destination scheme is not allowed, logging the
  rejection, instead of raising `DisallowedRedirect`.
- Add tests for `http`, `https`, relative paths, `mailto`, `tel`, `ftp`, `ftps`
  and a disallowed scheme.

**Acceptance criteria:**
- [ ] An `ftps://` destination redirects successfully.
- [ ] A disallowed scheme falls back to the 403 page without a 500.
- [ ] Relative paths and dynamic destinations still redirect.
- [ ] No redirect-response class is created per request.
- [ ] Tests cover every scheme.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/audience.py`
- `tests/core/test_page_audience.py`

**Blocking stories:** none.

**Current status:** **Ready**.

---

## CH-4 — Bound and centralise model-autocomplete block options

**User story:** As an editor, I want autocomplete block options to use the
configured queryset safely and stay bounded on large tables.

**Required task:**
- Replace the inline queryset code with `dynamic.querysets.base_queryset`.
- Apply a documented cap (the feed `choice_limit` default of 100) and order
  results deterministically.
- Validate `value_field` and `label_field` against the model; log and fall back
  to `pk`/`__str__` on invalid names.
- Keep `select_related`/`prefetch_related` from the context model config.
- Add tests for custom querysets, eager loading, cap, ordering and invalid field
  names.

**Acceptance criteria:**
- [ ] Options honour the configured queryset and eager loading.
- [ ] Results are capped and ordered.
- [ ] Invalid `value_field`/`label_field` names do not silently produce blanks.
- [ ] No unbounded table iteration remains.
- [ ] Tests cover the branches above.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/inputs.py`
- `src/wagtail_daisIE/dynamic/querysets.py`
- `tests/blocks/test_feedback_input_blocks.py`
- `tests/dynamic/test_dynamic_context_models.py`

**Blocking stories:** none.

**Current status:** **Ready**.

---

## CH-5 — Narrow exception handling in resolution, pagination, forms and campaigns

**User story:** As a maintainer, I want programming errors to surface while
expected failures degrade predictably.

**Required task:**
- Add one `object_edit_url(obj)` helper for `get_absolute_url()` and use it in
  `dynamic/blocks.py` and `dynamic/resolvers.py`; catch only
  `NoReverseMatch`/`AttributeError`, log at warning.
- Narrow `resolve_binding`’s catch to documented resolution exceptions; do not
  convert arbitrary programming errors into `None`.
- Deduplicate the two pagination fallbacks; keep one fallback around
  `CountlessPaginator` construction only, with a structured warning, and never
  retry `get_page`.
- Replace `forms/builder.py`’s `except TypeError` callback retry with signature
  inspection (reuse `call_with_request_page`).
- In `notifications/campaigns.py`, catch only delivery/template exceptions per
  recipient; let unexpected errors propagate and fail the campaign loudly.
- Add tests proving each path logs and continues, or raises, as specified.

**Acceptance criteria:**
- [ ] No `except Exception` remains in the listed resolution, pagination,
      form-callback or campaign paths.
- [ ] A broken `get_absolute_url` logs and omits only the edit link.
- [ ] Pagination makes one count query at most and logs one warning if the
      countless path is rejected.
- [ ] User callbacks are invoked exactly once.
- [ ] Unexpected campaign errors are not swallowed.
- [ ] Tests cover each path.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/blocks.py`
- `src/wagtail_daisIE/dynamic/resolvers.py`
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/forms/builder.py`
- `src/wagtail_daisIE/notifications/campaigns.py`
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/feeds/test_data_components.py`
- `tests/notifications/test_notification_campaigns.py`

**Blocking stories:** none.

**Current status:** **Ready**.

---

## CH-6 — Align binding-search limits and remove redundant endpoint guards

**User story:** As a maintainer, I want the client and server to agree on search
limits and the endpoint to have one permission/filter path.

**Required task:**
- Decide and document one limit policy (client requests 20 or up to 50; server
  enforces the same maximum).
- Update `context_binding_form.html` and `dynamic/views.py` to the same value.
- Remove `_configured_models()`; use `_config_for_model()` returning `None` as the
  single rejection path.
- Remove the unreachable `Page.DoesNotExist` from `_resolve_source_page`.
- Add tests for the limit boundary, unconfigured model and invalid/overflow
  `source_page`.

**Acceptance criteria:**
- [ ] Client and server use one documented result limit.
- [ ] Unconfigured models return 404 through one guard.
- [ ] Invalid and overflow `source_page` values are ignored with a warning.
- [ ] No unreachable exception remains.
- [ ] Tests cover the boundaries.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/views.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/admin/context_binding_form.html`
- `tests/dynamic/test_dynamic_context_models.py`
- `docs/context-models.md`

**Blocking stories:** none.

**Current status:** **Ready**.

---

# Epic 16 — Close acceptance gaps in completed stories

**Outcome:** UI-3, UI-4, UI-5, FL-1, FL-3, FL-4, TS-2 and the UI-1/FD-4
evidence match their roadmap acceptance criteria exactly.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| AG-1 | Complete UI-3 binding lifecycle and per-request label cache | Ready | — |
| AG-2 | Complete UI-5 selector documentation and JS tests | Ready | — |
| AG-3 | Add the FL-3/FL-4 field-layout rendering matrix | Blocked | AG-5 |
| AG-4 | Tighten UI-1/FD-4 query-budget evidence | Ready | — |
| AG-5 | Remove the inert field-layout choice-options control | Ready | — |
| AG-6 | Surface the Toggle/Swap logic label in the control-key chooser | Ready | — |
| AG-7 | Honour the ContextModel `fields` allow-list | Ready | — |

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
- [ ] Repeated bindings on one page resolve each object once per request.
- [ ] Opening an edit page with saved bindings makes zero binding XHRs.
- [ ] Saved, new, deleted, out-of-scope and model-change states are covered by
      tests.
- [ ] No database query occurs at import time.
- [ ] UI-3 acceptance is fully checked.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/blocks.py`
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/core/test_widgets.py`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] No docstring claims per-model selects or `w-rules` wiring.
- [ ] JS tests cover repopulation, value preservation and reset.
- [ ] Docs match the implementation.
- [ ] UI-5 acceptance is fully checked.

**Expected file changes:**
- `src/wagtail_daisIE/forms/fields.py`
- `src/wagtail_daisIE/static/wagtail_daisIE/js/model_field_select.js`
- `tests/forms/test_form_pages.py`
- new `tests/js/model_field_select.test.mjs`
- `docs/forms.md`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] FL-4’s required set (input, textarea, select, range, file) is covered.
- [ ] Fieldset group layout and radio option layout have direct render tests.
- [ ] Action-preset layout is covered.
- [ ] Hidden/sr-only input and label combinations are covered for each type.
- [ ] No duplicate helper markup remains in the test suite.

**Expected file changes:**
- `tests/blocks/test_feedback_input_blocks.py`
- `tests/blocks/test_field_layout.py`
- `tests/dynamic/test_action_blocks.py`
- `tests/forms/test_form_pages.py` (shared helper only)

**Blocking stories:** AG-5.

**Current status:** **Blocked by AG-5** (the matrix must not assert removed
controls).

---

## AG-4 — Tighten UI-1/FD-4 query-budget evidence

**User story:** As a maintainer, I want eager-loading and N+1 evidence to assert
the exact contract, not an upper bound.

**Required task:**
- Add a `select_related` query-shape test for context-model queries.
- Tighten the feed item relation test to assert zero per-item growth.
- Record the counted-query policy in the test names and docs.

**Acceptance criteria:**
- [ ] `select_related` is proven independently of `prefetch_related`.
- [ ] The N+1 test fails if per-item queries are added.
- [ ] Query budgets are documented.
- [ ] UI-1 and FD-4 evidence is unambiguous.

**Expected file changes:**
- `tests/dynamic/test_dynamic_context_models.py`
- `tests/feeds/test_data_components.py`
- `docs/data-components.md`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] No editor control is stored and ignored.
- [ ] Choice layout remains configurable for fieldsets, radios and form pages.
- [ ] `field_options_css` no longer appears in any context.
- [ ] FL-1 and docs describe only working controls.
- [ ] Tests are updated.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/field_layout.py`
- `tests/blocks/test_field_layout.py`
- `tests/core/test_sparse_storage.py`
- `docs/forms.md`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] The control-key datalist shows friendly labels when provided.
- [ ] Unlabelled keys still appear.
- [ ] Duplicate keys remain rejected by block validation.
- [ ] TS-2’s logic key/label promise is accurate.
- [ ] JS and Python tests cover the behaviour.

**Expected file changes:**
- `src/wagtail_daisIE/static/wagtail_daisIE/js/block_controllers.js`
- `src/wagtail_daisIE/blocks/inputs.py`
- `src/wagtail_daisIE/blocks/layout_components.py`
- `tests/blocks/test_visibility.py`
- new/updated JS test under `tests/js/`
- `docs/visibility.md`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] A configured allow-list restricts documented fields in help and panels.
- [ ] An empty allow-list keeps current behaviour.
- [ ] Unknown names are logged and ignored.
- [ ] The documented setting and implementation agree.
- [ ] Tests cover each branch.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/registry.py`
- `tests/dynamic/test_dynamic_context_models.py`
- `docs/context-models.md`

**Blocking stories:** none.

**Current status:** **Ready**.

---

# Epic 17 — Refactor for DRY, SOLID and KISS

**Outcome:** feed rendering, filter selection, field layout and action helpers
each have one implementation, without changing observable behaviour.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| RF-1 | Decompose `render_feed` into pagination, filter, order and render stages | Blocked | CH-1 |
| RF-2 | Centralise filter-selection iteration and choice normalisation | Ready | — |
| RF-3 | Centralise button-appearance and stream-value helpers | Ready | — |
| RF-4 | Collapse field-layout mixins and repeated declarations | Blocked | AG-5 |
| RF-5 | Deduplicate action button/form helpers and naming | Blocked | CH-2 |
| RF-6 | Deduplicate item rendering and form field accessors | Ready | — |
| RF-7 | Stabilise PaletteStreamBlock child resolution | Ready | — |
| RF-8 | Remove duck-typing, private reach-throughs and `clean()` side effects | Blocked | CH-5 |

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
- [ ] `render_feed` is orchestration only and no longer parses pagination
      inline.
- [ ] `build_filters`/`resolve_order` take a resolved state object, not repeated
      optional parameters.
- [ ] Existing feed tests pass unchanged.
- [ ] Query counts and HTML output are unchanged.
- [ ] New unit tests cover each stage.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `tests/feeds/test_data_components.py`

**Blocking stories:** CH-1.

**Current status:** **Blocked by CH-1**.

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
- [ ] The filter-selection loop exists once.
- [ ] One option normaliser serves forms, feeds and input blocks.
- [ ] Behaviour is unchanged for existing tests.
- [ ] No duplicate type-splitting or `model:key` parsing remains.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/forms/builder.py`
- `src/wagtail_daisIE/blocks/inputs.py`
- `tests/feeds/test_data_components.py`
- `tests/forms/test_form_pages.py`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] One button-appearance helper is used everywhere.
- [ ] One stream-unwrapping helper is used everywhere.
- [ ] Existing appearance tests pass unchanged.
- [ ] No private duplicate remains.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/css.py`
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/dynamic/resolvers.py`
- `tests/blocks/test_blocks.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] One mixin implements field, group and option layout context.
- [ ] Each input block declares the layout field through the mixin, not by
      copy-paste.
- [ ] The editor “Field layout” group is added by one helper.
- [ ] No unused `sr_only` context keys remain.
- [ ] Rendering and form-layout tests pass unchanged.

**Expected file changes:**
- `src/wagtail_daisIE/base_blocks/field_layout.py`
- `src/wagtail_daisIE/blocks/inputs.py`
- `tests/blocks/test_field_layout.py`
- `tests/blocks/test_feedback_input_blocks.py`

**Blocking stories:** AG-5.

**Current status:** **Blocked by AG-5**.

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
- [ ] One legacy confirmation adapter exists.
- [ ] One action-URL helper exists.
- [ ] One confirmation-presence name is used.
- [ ] Action button fields are tested and stay in sync with the button base.
- [ ] Existing action tests pass.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `src/wagtail_daisIE/blocks/link.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** CH-2.

**Current status:** **Blocked by CH-2**.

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
- [ ] Feed and calendar item rendering share one implementation.
- [ ] Form field stream accessors use one helper.
- [ ] Output HTML is unchanged.
- [ ] Existing feed/calendar/form tests pass.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/feeds/blocks_data.py`
- `src/wagtail_daisIE/forms/fields.py`
- `tests/feeds/test_data_components.py`
- `tests/forms/test_form_pages.py`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] No `self.__dict__` access is needed for palette resolution.
- [ ] Migrations still serialise as `wagtail_daisIE.blockref.RegisteredBlock`.
- [ ] Tab palette and compact-block tests pass.
- [ ] A future Wagtail child-block assignment cannot silently break palettes.

**Expected file changes:**
- `src/wagtail_daisIE/blocks/stream.py`
- `tests/core/test_compact_blocks.py`
- `tests/blocks/test_tabs.py`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] A mis-wired feed fails loudly instead of rendering with silent defaults.
- [ ] No private model-meta reach-through remains.
- [ ] `render_stream` accepts only documented shapes.
- [ ] `clean()` performs no mutation beyond returning validated value.
- [ ] Tests cover the contracts.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/action_blocks.py`
- `tests/feeds/test_data_components.py`
- `tests/dynamic/test_action_blocks.py`

**Blocking stories:** CH-5.

**Current status:** **Blocked by CH-5**.

---

# Epic 18 — Remove dead and unreachable code

**Outcome:** no maintained symbol, setting or template is unreachable, and no
documented helper lacks a consumer or documentation.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| DC-1 | Remove write-only contextvars and their hooks | Ready | — |
| DC-2 | Remove orphaned modules, helpers and constants | Ready | — |
| DC-3 | Remove dead feed code, test-only wrappers and unused context keys | Blocked | RF-2 |
| DC-4 | Remove the dead MJML nesting data and unreachable email blocks | Ready | — |
| DC-5 | Audit remaining public helpers and stale settings/docstrings | Ready | — |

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
- [ ] No write-only contextvar remains.
- [ ] Form-page model-field selection still works.
- [ ] The admin create/edit hooks contain no dead assignments.
- [ ] Tests cover the surviving selector path.

**Expected file changes:**
- `src/wagtail_daisIE/context.py`
- `src/wagtail_daisIE/wagtail_hooks.py`
- `src/wagtail_daisIE/forms/models.py`
- `tests/forms/test_form_pages.py`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] Every listed symbol is deleted.
- [ ] No import or `__all__` references a deleted symbol.
- [ ] `ruff check` on changed files reports no unused imports.
- [ ] Docs do not mention deleted helpers.
- [ ] Full tests still import and pass.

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

**Current status:** **Ready**.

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
- [ ] No production or test reference remains to any listed symbol.
- [ ] Feed filter, pagination and layout tests pass via public functions.
- [ ] No unused context key is produced.
- [ ] Query counts and rendered HTML are unchanged.

**Expected file changes:**
- `src/wagtail_daisIE/dynamic/feeds.py`
- `src/wagtail_daisIE/dynamic/views.py`
- `tests/feeds/test_data_components.py`
- `tests/core/test_main_design.py` (only if it references a removed key)

**Blocking stories:** RF-2.

**Current status:** **Blocked by RF-2**.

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
- [ ] The MJML module contains only attributes the renderer reads.
- [ ] No dead email block or template remains.
- [ ] Email rendering and MJML tests pass unchanged.
- [ ] Docs describe only live email components.

**Expected file changes:**
- `src/wagtail_daisIE/notifications/mjml.py`
- `src/wagtail_daisIE/notifications/email_blocks/leaves.py`
- `src/wagtail_daisIE/templates/wagtail_daisIE/emails/blocks/blockquote.html`
  (delete)
- `tests/notifications/test_email_mjml.py`
- `docs/emails.md`

**Blocking stories:** none.

**Current status:** **Ready**.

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
- [ ] Every retained public symbol has a doc entry or test.
- [ ] Every unused optional path is removed or tested.
- [ ] No placeholder or stale docstring remains.
- [ ] No obsolete Django setting remains.
- [ ] Legacy query glue is justified or removed.

**Expected file changes:**
- `src/wagtail_daisIE/tailwindcss/compiler.py`, `__init__.py`
- `src/wagtail_daisIE/blocks/palettes.py`
- `src/wagtail_daisIE/detail_pages/registry.py`
- `src/wagtail_daisIE/notifications/registry.py`
- `src/wagtail_daisIE/allauth_emails/catalogue.py`
- `src/wagtail_daisIE/icons/registry.py`
- `src/wagtail_daisIE/forms/fields.py`
- `src/wagtail_daisIE/test/settings.py`
- `src/wagtail_daisIE/static/wagtail_daisIE/js/feed_controls.js`
- `tests/` for retained helpers
- `docs/extending.md`

**Blocking stories:** none.

**Current status:** **Ready**.

---

# Epic 19 — Test suite hygiene

**Outcome:** the suite keeps only tests that guard package-maintained
complexity, shares fixtures, and produces trustworthy signals.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| TH-1 | Fix tautological and duplicate tests | Ready | — |
| TH-2 | Remove low-value upstream and absence guards | Ready | — |
| TH-3 | Consolidate shared fixtures and helpers | Ready | — |
| TH-4 | Speed up demo loader tests | Ready | — |
| TH-5 | Cover untested complex branches | Blocked | CH-1, CH-6, AG-1 |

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

**Current status:** **Ready**.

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

**Current status:** **Ready**.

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
- Parametrise the four legacy-confirmation normalisation tests.

**Acceptance criteria:**
- [ ] No fixture is copy-pasted in more than one test module.
- [ ] Registry resets cannot leak between tests.
- [ ] Legacy confirmation coverage is one parametrised test.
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

**Current status:** **Ready**.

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

**Current status:** **Ready**.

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

**Blocking stories:** CH-1, CH-6, AG-1.

**Current status:** **Blocked by CH-1, CH-6 and AG-1**.

---

# Epic 20 — Roadmap and documentation reconciliation

**Outcome:** the roadmap and docs describe exactly what exists, and generated
assets are committed deliberately.

## Status overview

| ID | Story | Status | Blocked by |
|---|---|---|---|
| RM-1 | Reconcile roadmap statuses, checkboxes and acceptance wording | Blocked | Epics 15–19 |
| RM-2 | Reconcile docs with implemented behaviour | Blocked | AG-5, AG-6, AG-7, DC-2, DC-4, DC-5 |
| RM-3 | Keep the generated base stylesheet in sync | Ready | — |

---

## RM-1 — Reconcile roadmap statuses, checkboxes and acceptance wording

**User story:** As a maintainer, I want the roadmap to be trustworthy at a
glance.

**Required task:**
- Check the acceptance boxes for FT-1, AR-1 (or mark superseded), UI-1…UI-5 and
  FD-1…FD-4.
- Update FL-1 to reflect the removed `options` control.
- Update UI-4 to the implemented search limit.
- Update TS-2 to reflect the surfaced `logic_label`.
- Add the new epics to `V-1`’s blocking list and acceptance criteria.
- Check the shared definition-of-done items actually satisfied.
- Record the new stories’ evidence as they complete.

**Acceptance criteria:**
- [ ] No Done story has unchecked acceptance without an explicit superseded
      note.
- [ ] Acceptance wording matches code.
- [ ] `V-1` lists every new story and covers the new behaviours.
- [ ] The definition-of-done checklist reflects real verification.

**Expected file changes:**
- `ROADMAP.md`

**Blocking stories:** all stories in Epics 15–19.

**Current status:** **Blocked by Epics 15–19**.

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

**Current status:** **Blocked by AG-5, AG-6, AG-7, DC-2, DC-4 and DC-5**.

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
- [ ] The working tree is clean for `daisie-base.css`.
- [ ] The committed file matches `just build-css` output.
- [ ] No manual edit of generated CSS is required.
- [ ] Handover output records the rebuild.

**Expected file changes:**
- `src/wagtail_daisIE/static/wagtail_daisIE/css/daisie-base.css`
- optionally `.github/workflows/test.yml` or `justfile` for a drift check

**Blocking stories:** none.

**Current status:** **Ready** — requires a build/handover step.

---

## Dependency order for the new epics

1. **CH-1…CH-6** first: they fix behaviour before refactoring.
2. **RF-2** and **RF-3** can run in parallel with CH work; **RF-1** follows CH-1.
3. **RF-4** follows **AG-5**; **RF-5** follows **CH-2**; **RF-8** follows **CH-5**.
4. **DC-1**, **DC-2**, **DC-4** are independent; **DC-3** follows **RF-2**;
   **DC-5** last among cleanup.
5. **AG-1…AG-7** can run alongside Epics 15 and 17; **AG-3** follows **AG-5**.
6. **TH-1…TH-4** are independent; **TH-5** follows **CH-1**, **CH-6**, **AG-1**.
7. **RM-1** and **RM-2** last; **RM-3** any time.
8. **V-1** remains last and must list all new stories.
