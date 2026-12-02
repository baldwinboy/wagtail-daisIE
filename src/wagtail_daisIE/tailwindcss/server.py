"""Server-side HTML-to-CSS compilation for self-contained pages.

The browser JIT path (``orchestration.prepare_html``) extracts classes, plans a
compilation and lets the browser fetch the result. A downstream project that
needs a frozen, self-contained page calls :func:`compile_css_for_html` instead:
it returns the complete stylesheet for one HTML fragment or document in a
single blocking call, or raises.
"""

from __future__ import annotations

import hashlib
import logging

from django.conf import settings
from django.core.cache import cache

from ..theme_css import all_themes_css
from . import artifacts, compiler


logger = logging.getLogger(__name__)

#: Bumped when the compiler output changes shape, invalidating cached CSS.
SERVER_CACHE_VERSION = "v1"


def _theme_fingerprint(theme, theme_css: str) -> str:
    name = getattr(theme, "name", "") if theme is not None else ""
    digest = hashlib.sha256(theme_css.encode("utf-8")).hexdigest()[:16]
    return f"{name}:{digest}"


def _cache_key(input_token: str, theme_key: str) -> str | None:
    """Return the server-side cache key, or ``None`` when caching is disabled."""
    if not getattr(settings, "WAGTAIL_DAISIE_TAILWIND_SERVER_CACHE", True):
        return None
    prefix = getattr(
        settings, "WAGTAIL_DAISIE_TAILWIND_CACHE_PREFIX", "daisie-tailwind"
    )
    return f"{prefix}:server:{SERVER_CACHE_VERSION}:{theme_key}:{input_token}"


def compile_css_for_html(html: str, *, theme=None, fragment: bool = False) -> str:
    """Return the complete CSS for ``html``, including theme variables.

    ``html`` is a document or fragment containing the classes to compile.
    ``theme`` is a ``DaisyUITheme`` instance; when omitted, every configured
    theme is included, matching what page templates emit.

    Raises :class:`~wagtail_daisIE.tailwindcss.compiler.TailwindCompilationError`
    when compilation fails, times out or exceeds the configured maximum size.
    Partial CSS is never returned.
    """
    if not isinstance(html, str):
        raise compiler.TailwindCompilationError("HTML must be a string.")

    theme_css = all_themes_css(theme)
    theme_key = _theme_fingerprint(theme, theme_css)

    classnames = compiler.extract_class_names(html, fragment=fragment)
    if not classnames:
        # No utilities to compile: the theme CSS is still complete output.
        return theme_css

    try:
        input_stylesheet = compiler.build_input_stylesheet(
            classnames, fragment=fragment
        )
    except compiler.TailwindCompilationError:
        raise
    if not input_stylesheet:
        return theme_css

    token = artifacts.token_for(input_stylesheet)
    key = _cache_key(token, theme_key)
    if key is not None:
        cached = _cache_get(key)
        if cached is not None:
            return cached

    utilities = compiler.compile_input_stylesheet(input_stylesheet)
    output = f"{theme_css}\n\n{utilities}" if theme_css else utilities

    # ``compile_input_stylesheet`` validates the utilities; validate the
    # combined output so the size limit covers what is actually returned.
    from .validators import CssValidationError, validate_css

    try:
        validate_css(output)
    except CssValidationError as exc:
        raise compiler.TailwindCompilationError(
            "Compiled stylesheet is invalid."
        ) from exc

    if key is not None:
        _cache_set(key, output)
    return output


def _cache_get(key: str) -> str | None:
    try:
        return cache.get(key)
    except Exception:  # pragma: no cover - cache backend boundary
        logger.warning("Tailwind server CSS cache read failed", exc_info=True)
        return None


def _cache_set(key: str, value: str) -> None:
    timeout = int(getattr(settings, "WAGTAIL_DAISIE_TAILWIND_ARTIFACT_TTL", 604800))
    try:
        cache.set(key, value, timeout=timeout)
    except Exception:  # pragma: no cover - cache backend boundary
        logger.warning("Tailwind server CSS cache write failed", exc_info=True)


__all__ = ["SERVER_CACHE_VERSION", "compile_css_for_html"]
