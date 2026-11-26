from django import template
from django.conf import settings
from django.template.loader import render_to_string
from django.templatetags.static import static
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from wagtail_daisIE.tailwindcss import placeholder_html


register = template.Library()


@register.simple_tag(takes_context=True)
def daisie_switch_css(context, key, scope=""):
    """Emit CSS for one switch controller, deduplicated per request."""
    from ..base_blocks.visibility import build_switch_css

    css = build_switch_css(key, scope)
    if not css:
        return ""
    request = context.get("request") if context is not None else None
    if request is not None:
        seen = getattr(request, "daisie_switch_css_seen", None)
        if seen is None:
            seen = set()
            request.daisie_switch_css_seen = seen
        marker = (scope or "page", str(key).strip())
        if marker in seen:
            return ""
        seen.add(marker)
    return format_html("<style>{}</style>", mark_safe(css))  # noqa: S308


@register.inclusion_tag("wagtail_daisIE/tags/favicon.html", takes_context=True)
def daisyui_favicon(context):
    """Render favicon/PWA ``<link>`` and ``<meta>`` tags, if configured."""
    from django.urls import NoReverseMatch, reverse

    from ..assets.models import DaisyUIFavicon

    try:
        favicon = DaisyUIFavicon.for_request(context.get("request"))
    except Exception:  # pragma: no cover - table may not exist yet
        favicon = None

    def _url(name):
        try:
            return reverse(f"wagtail_daisIE_favicon:{name}")
        except NoReverseMatch:  # project has not included the URLs
            return ""

    return {
        "favicon": favicon,
        "manifest_url": _url("manifest"),
        "browser_config_url": _url("browser_config"),
    }


@register.inclusion_tag("wagtail_daisIE/tags/theme.html")
def daisyui_theme_css(theme):
    return {"theme": theme}


@register.simple_tag
def daisyui_theme_inline_css(theme):
    colors = theme.colors.first()
    radii = theme.radii.first()
    sizes = theme.sizes.first()
    effects = theme.effects.first()

    lines = [f'[data-theme="{theme.name}"] {{']
    lines.append(f"  color-scheme: {theme.color_scheme};")

    if colors:
        lines.append("")
        for var_name, value in (
            ("--color-primary", colors.primary),
            ("--color-primary-content", colors.primary_content),
            ("--color-secondary", colors.secondary),
            ("--color-secondary-content", colors.secondary_content),
            ("--color-accent", colors.accent),
            ("--color-accent-content", colors.accent_content),
            ("--color-neutral", colors.neutral),
            ("--color-neutral-content", colors.neutral_content),
            ("--color-base-100", colors.base_100),
            ("--color-base-200", colors.base_200),
            ("--color-base-300", colors.base_300),
            ("--color-base-content", colors.base_content),
            ("--color-info", colors.info),
            ("--color-info-content", colors.info_content),
            ("--color-success", colors.success),
            ("--color-success-content", colors.success_content),
            ("--color-warning", colors.warning),
            ("--color-warning-content", colors.warning_content),
            ("--color-error", colors.error),
            ("--color-error-content", colors.error_content),
        ):
            lines.append(f"  {var_name}: {value};")

    if radii:
        lines.append("")
        lines.append(f"  --radius-selector: {radii.selector};")
        lines.append(f"  --radius-field: {radii.field};")
        lines.append(f"  --radius-box: {radii.box};")

    if sizes:
        lines.append("")
        lines.append(f"  --size-selector: {sizes.selector};")
        lines.append(f"  --size-field: {sizes.field};")
        lines.append(f"  --border: {sizes.border};")

    if effects:
        lines.append("")
        lines.append(f"  --depth: {1 if effects.depth else 0};")
        lines.append(f"  --noise: {1 if effects.noise else 0};")

    lines.append("}")

    return mark_safe("\n".join(lines))  # noqa: S308


# ---------------------------------------------------------------------------
# Blocks extra template tags
# ---------------------------------------------------------------------------


@register.inclusion_tag("wagtail_daisIE/blocks/menu_block.html", takes_context=True)
def daisyui_menu(context, menu_name, css_class=""):
    """Render a DaisyUIMenu snippet by name.

    Usage::

        {% load wagtail_daisIE_tags %}
        {% daisyui_menu "Main Navigation" css_class="bg-base-200" %}
    """
    from ..dynamic.resolvers import parse_bindings, resolve_context_models
    from ..menus.models import DaisyUIMenu
    from ..notifications.context import build_context

    request = context.get("request")
    values = build_context(request=request)

    try:
        menu = DaisyUIMenu.objects.get(name=menu_name)
    except DaisyUIMenu.DoesNotExist:
        return {
            "menu": None,
            "menu_items": [],
            "menu_css": css_class,
            "request": request,
            "menu_theme": None,
            "menu_item_css": "",
            "menu_item_style": "",
            "menu_design_css": "",
            "menu_design_style": "",
            "main_container_design_css": "",
            "main_container_design_style": "",
            "end_container_design_css": "",
            "end_container_design_style": "",
            **values,
        }

    values.update(
        resolve_context_models(
            request, page=context.get("page"), bindings=parse_bindings(menu)
        )
    )

    return {
        "menu": menu,
        "menu_items": menu.body,
        "menu_css": css_class,
        "request": request,
        "daisyui_theme": context.get("daisyui_theme"),
        # The menu follows the active page/cookie theme; a stored menu theme is
        # only a fallback for contexts without a themed page (e.g. previews).
        "menu_theme": context.get("daisyui_theme") or menu.get_theme(),
        "menu_item_css": menu.get_item_css(),
        "menu_item_style": menu.get_item_style(),
        "menu_design_css": menu.get_menu_design_css(),
        "menu_design_style": menu.get_menu_design_style(),
        "main_container_design_css": menu.get_main_container_design_css(),
        "main_container_design_style": menu.get_main_container_design_style(),
        "end_container_design_css": menu.get_end_container_design_css(),
        "end_container_design_style": menu.get_end_container_design_style(),
        **values,
        "daisie_visibility_scope": "menu",
    }


@register.inclusion_tag("wagtail_daisIE/tags/background_css.html")
def daisyui_theme_background_css(theme):
    """Render background CSS for a theme.

    Usage::

        {% load wagtail_daisIE_tags %}
        {% daisyui_theme_background_css daisyui_theme %}
    """
    return {"theme": theme}


@register.simple_tag
def daisyui_theme_background_inline_css(theme):
    """Return background CSS string for a theme.

    Supports multiple layers: solid colours, gradients with stops, and
    images with positioning, size, and repeat.
    """
    bg = theme.background.first()
    if not bg:
        return ""

    css_value = bg.get_effective_background()
    if not css_value:
        return ""

    lines = [
        f'[data-theme="{theme.name}"], :root:has(.theme-controller[value="{theme.name}"]:checked) {{',
        f"  background: {css_value};",
        "}",
    ]
    return mark_safe("\n".join(lines))  # noqa: S308


@register.inclusion_tag("wagtail_daisIE/tags/font_cdns.html")
def daisyui_theme_font_cdns(theme):
    """Render font CDNs for a theme.

    Usage::

        {% load wagtail_daisIE_tags %}
        {% daisyui_theme_font_cdns daisyui_theme %}
    """
    return {"theme": theme}


@register.simple_tag
def daisyui_theme_font_inline_cdns(theme):
    """Return font CDNs string for a theme."""
    font_cdns = theme.font_cdns.all()
    if not font_cdns:
        return ""

    lines = [f'<link rel="stylesheet" href="{cdn.url}">' for cdn in font_cdns]

    return mark_safe("\n".join(lines))  # noqa: S308


@register.inclusion_tag("wagtail_daisIE/tags/font_css.html")
def daisyui_theme_font_css(theme):
    """Render font CSS for a theme.

    Usage::

        {% load wagtail_daisIE_tags %}
        {% daisyui_theme_font_css daisyui_theme %}
    """
    return {"theme": theme}


@register.simple_tag
def daisyui_theme_font_inline_css(theme):
    """Return font CSS string for a theme."""
    html = render_to_string("wagtail_daisIE/tags/font_css.html", {"theme": theme})
    if "<style>" not in html:
        return ""
    css = html.split("<style>", 1)[1].split("</style>", 1)[0]
    return mark_safe(css.strip())  # noqa: S308


@register.inclusion_tag("wagtail_daisIE/tags/full_css.html")
def daisyui_theme_full_css(theme):
    """Render complete theme CSS (colors + radii + sizes + effects + background + fonts).

    Usage::

        {% load wagtail_daisIE_tags %}
        {% daisyui_theme_full_css daisyui_theme %}
    """
    return {"theme": theme}


@register.inclusion_tag("wagtail_daisIE/tags/all_themes_css.html")
def daisyui_all_themes_css(theme=None):
    """Render the CSS variables for every configured theme.

    With only the active theme's variables in the document, any ``data-theme``
    (or the theme toggle) that names another theme has no variables and daisyUI's
    built-in ``prefers-color-scheme: dark`` fallback can leak in. Emitting them
    all keeps every page and the toggle consistent.

    ``theme`` is included even when the database query fails (for example on an
    error page with the database down), so callers do not need a second
    single-theme inclusion.
    """
    from ..models import DaisyUITheme

    try:
        themes = list(DaisyUITheme.objects.all())
    except Exception:  # pragma: no cover - e.g. error pages with the DB down
        themes = []

    if theme:
        theme_pk = getattr(theme, "pk", None)
        if theme_pk is None or not any(item.pk == theme_pk for item in themes):
            themes.append(theme)
    return {"themes": themes}


@register.simple_tag
def daisyui_theme_full_inline_css(theme):
    """Return complete theme CSS string."""
    base_css = daisyui_theme_inline_css(theme)
    bg_css = daisyui_theme_background_inline_css(theme)
    font_css = daisyui_theme_font_inline_css(theme)

    parts = [css for css in [base_css, bg_css, font_css] if css]
    return mark_safe("\n\n".join(parts))  # noqa: S308


# ---------------------------------------------------------------------------
# Icons
# ---------------------------------------------------------------------------


@register.simple_tag
def daisyui_icon(value, size=None, color=None, label=None):
    """Render a stored universal icon value.

    Usage::

        {% load wagtail_daisIE_tags %}
        {% daisyui_icon item.icon size="1.25em" label="Home" %}
    """
    from ..icons import render_icon

    return render_icon(value, size=size, color=color, label=label)


@register.inclusion_tag("wagtail_daisIE/tags/icon_assets.html")
def daisyui_icon_assets():
    """Render the head assets required by the enabled icon providers."""
    from ..icons import icon_assets

    return {"assets": icon_assets()}


@register.simple_tag
def daisyui_email_icon(value, size=None, color=None):
    """Render an icon as an email-safe data-URI image.

    Usage in MJML templates::

        {% daisyui_email_icon value.icon size=16 color="#111111" %}
    """
    from ..icons.email import render_icon_email

    try:
        size_px = int(size) if size else 16
    except (TypeError, ValueError):
        size_px = 16
    return render_icon_email(value, size_px=size_px, color=color or "#000000")


@register.filter
def is_active(item, request):
    """Return whether a menu item points at the current request path."""
    checker = getattr(item, "is_active", None)
    if callable(checker):
        return checker(request)
    return False


@register.filter
def menu_item_is_static(item):
    """Return whether a menu item is not immediately clickable."""
    from ..blocks.menu_items import is_static_menu_block

    return is_static_menu_block(getattr(item, "block_type", ""))


@register.simple_tag
def unplaced_form_fields(page, form):
    """Return the bound fields that ``page.body`` does not already render.

    Fields the author placed with the ``form_field`` body block are skipped so
    they are not repeated in the form's own field loop.
    """
    if form is None:
        return []
    getter = getattr(page, "get_placed_field_names", None)
    placed = set(getter()) if callable(getter) else set()
    return [form[name] for name in form.fields if name not in placed]


# ---------------------------------------------------------------------------
# Messages / theme persistence
# ---------------------------------------------------------------------------


@register.inclusion_tag("wagtail_daisIE/tags/messages.html", takes_context=True)
def daisie_messages(context):
    """Render Django messages as DaisyUI alerts.

    Action confirmations carry their alert colour/style/direction in
    ``message.extra_tags``; other messages fall back to their level tag.
    """
    return {"messages": context.get("messages")}


@register.simple_tag
def daisyui_theme_script():
    """Render the theme persistence script tag.

    Add it to the ``<head>`` (or just before ``</body>``) of every base
    template so the visitor's chosen DaisyUI theme survives navigation.
    """
    return format_html(
        '<script src="{}" defer></script>',
        static("wagtail_daisIE/js/theme_persistence.js"),
    )


@register.simple_tag
def daisie_htmx():
    """Render the htmx script tag (from ``django-htmx``) when enabled.

    Controlled by ``WAGTAIL_DAISIE_HTMX`` (default on) and
    ``WAGTAIL_DAISIE_HTMX_VERSION`` (default 2). Returns an empty string when
    disabled or when ``django_htmx`` is not installed, so templates stay
    portable.
    """
    if not getattr(settings, "WAGTAIL_DAISIE_HTMX", True):
        return ""
    if "django_htmx" not in getattr(settings, "INSTALLED_APPS", []):
        return ""
    version = getattr(settings, "WAGTAIL_DAISIE_HTMX_VERSION", 2)
    return mark_safe(  # noqa: S308
        render_to_string("wagtail_daisIE/tags/htmx.html", {"version": version})
    )


@register.simple_tag(takes_context=True)
def daisie_block_css(context, value):
    """Return a themed block value's design classes for manual renders.

    Use when a nested block cannot be rendered with ``{% include_block %}``
    (for example inside a megamenu ``<button>``/``<span>``). Merges any
    inherited ``menu_default_css`` from the parent context, matching
    ``ThemedBlock.get_context``.
    """
    from ..base_blocks.css import build_class, build_design_css

    return build_class(
        (context or {}).get("menu_default_css", ""),
        build_design_css((value or {}).get("design")),
    )


@register.simple_tag
def daisie_design_css(value):
    """Return a block value's own design and responsive classes."""
    from ..base_blocks.css import build_class, build_design_css
    from ..base_blocks.responsive import build_responsive_css

    value = value or {}
    return build_class(
        build_design_css(value.get("design")),
        build_responsive_css(value.get("responsive")),
    )


@register.simple_tag
def daisie_design_style(value):
    """Return a block value's own background style."""
    from ..base_blocks.css import build_background_style

    return build_background_style((value or {}).get("design"))


@register.simple_tag(takes_context=True)
def daisyui_main_attrs(context, theme=None):
    """Render ``class``/``style`` attributes for the main container."""
    css = context.get("daisyui_main_css", "")
    style = context.get("daisyui_main_style", "")
    if not css and theme is not None:
        getter = getattr(theme, "get_main_design_css", None)
        if callable(getter):
            css = getter()
    if not style and theme is not None:
        getter = getattr(theme, "get_main_design_style", None)
        if callable(getter):
            style = getter()
    parts = []
    if css:
        parts.append(format_html(' class="{}"', css))
    if style:
        parts.append(format_html(' style="{}"', style))
    return mark_safe("".join(parts))  # noqa: S308


@register.simple_tag
def daisyui_jit_placeholder():
    """Return the base stylesheet, JIT placeholder, config and client script.

    Put it in ``<head>``, enable ``TailwindCSSMiddleware`` and include
    ``wagtail_daisIE.tailwindcss.urls``. The middleware fills the JSON config;
    ``tailwind_jit.js`` fetches or compiles the stylesheet and fills the
    placeholder.
    """
    return placeholder_html()
