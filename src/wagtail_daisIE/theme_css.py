"""Theme CSS shared by template tags and server-side compilation.

The page templates emit theme variables through
``{% daisyui_all_themes_css %}``; the server-side compiler appends the same CSS
so a frozen page has identical colours, radii and fonts. Both paths call this
module, so the two cannot drift.
"""

from __future__ import annotations

import logging


logger = logging.getLogger(__name__)


def theme_variable_css(theme) -> str:
    """Return the ``[data-theme=...]`` variable block for ``theme``."""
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
    return "\n".join(lines)


def theme_background_css(theme) -> str:
    """Return the background rule for ``theme``, or an empty string."""
    bg = theme.background.first()
    if not bg:
        return ""
    css_value = bg.get_effective_background()
    if not css_value:
        return ""
    lines = [
        f'[data-theme="{theme.name}"], '
        f':root:has(.theme-controller[value="{theme.name}"]:checked) {{',
        f"  background: {css_value};",
        "}",
    ]
    return "\n".join(lines)


def theme_font_css(theme) -> str:
    """Return the font ``<style>`` contents for ``theme``, or an empty string."""
    from django.template.loader import render_to_string

    html = render_to_string("wagtail_daisIE/tags/font_css.html", {"theme": theme})
    if "<style>" not in html:
        return ""
    return html.split("<style>", 1)[1].split("</style>", 1)[0].strip()


def theme_css(theme) -> str:
    """Return all CSS for one theme (variables, background and fonts)."""
    parts = [
        css
        for css in (
            theme_variable_css(theme),
            theme_background_css(theme),
            theme_font_css(theme),
        )
        if css
    ]
    return "\n\n".join(parts)


def all_themes_css(theme=None) -> str:
    """Return CSS for every configured theme, plus ``theme`` when given.

    A database failure (for example an error page with the database down) still
    includes the explicitly passed ``theme``.
    """
    from .models import DaisyUITheme

    try:
        themes = list(DaisyUITheme.objects.all())
    except Exception:  # pragma: no cover - e.g. error pages with the DB down
        logger.warning("Could not read themes for CSS output", exc_info=True)
        themes = []

    if theme is not None:
        theme_pk = getattr(theme, "pk", None)
        if theme_pk is None or not any(item.pk == theme_pk for item in themes):
            themes.append(theme)

    return "\n\n".join(css for css in (theme_css(item) for item in themes) if css)


__all__ = [
    "all_themes_css",
    "theme_background_css",
    "theme_css",
    "theme_font_css",
    "theme_variable_css",
]
