import logging

from urllib.parse import urlsplit

from django import forms
from django.conf import settings
from django.http import Http404, HttpResponseRedirect
from django.utils.module_loading import import_string
from django.utils.translation import gettext_lazy as _
from wagtail import blocks

from .compact import DaisieStructBlock


logger = logging.getLogger(__name__)

#: Schemes accepted by link destinations and their redirect responses.
AUDIENCE_DENIED_REDIRECT_SCHEMES = (
    "http",
    "https",
    "ftp",
    "ftps",
    "mailto",
    "tel",
)


class _AudienceDeniedRedirect(HttpResponseRedirect):
    allowed_schemes = list(AUDIENCE_DENIED_REDIRECT_SCHEMES)


def _audience_denied_redirect(url: str) -> HttpResponseRedirect | None:
    """Return a redirect for ``url``, or ``None`` when its scheme is rejected."""
    scheme = urlsplit(url).scheme.lower()
    if scheme and scheme not in AUDIENCE_DENIED_REDIRECT_SCHEMES:
        logger.warning(
            "Refusing audience-denied redirect with unsupported scheme %r: %r",
            scheme,
            url,
        )
        return None
    return _AudienceDeniedRedirect(url)


def get_audience_choices():
    return [
        (key, config["label"])
        for key, config in getattr(
            settings, "WAGTAIL_DAISIE_AUDIENCE_RULES", {}
        ).items()
    ]


def get_audience_rule(key):
    """Return the raw config for an audience rule key."""
    rules = getattr(settings, "WAGTAIL_DAISIE_AUDIENCE_RULES", {})
    return rules.get(key) or {}


def get_audience_rule_choices():
    """Choices for selecting a configured audience rule."""
    return [
        (key, config.get("label", key))
        for key, config in getattr(
            settings, "WAGTAIL_DAISIE_AUDIENCE_RULES", {}
        ).items()
    ]


def resolve_audience_queryset(key):
    """Return the User queryset for a rule key's optional ``queryset``.

    Rules are ``request``-based; campaigns need a way to select users without a
    request, so a rule may additionally declare ``"queryset":
    "myapp.audience.subscribers"`` (or a callable) returning a User queryset.
    Returns ``None`` when the rule has no queryset.
    """
    rule = get_audience_rule(key)
    target = rule.get("queryset")
    if not target:
        return None
    if callable(target):
        return target()
    try:
        factory = import_string(target)
    except ImportError as exc:
        logger.warning("Could not resolve audience queryset %r: %s", target, exc)
        return None
    return factory()


def evaluate_audience(audience_keys, request):
    """Evaluate a list of audience keys against the configured rules.

    Rules are looked up in ``WAGTAIL_DAISIE_AUDIENCE_RULES`` as dotted paths to
    callables that accept ``request`` and return a bool. The audience is
    considered allowed when **any** of the selected rules passes.

    Missing rules are ignored, and without a request (or with an empty audience)
    the content is always considered allowed so that previews and email
    rendering never hide content inadvertently.
    """
    if not audience_keys or request is None:
        return True
    rules = getattr(settings, "WAGTAIL_DAISIE_AUDIENCE_RULES", {})
    for key in audience_keys:
        config = rules.get(key)
        rule = (config or {}).get("rule")
        if not rule:
            continue
        if callable(rule):
            rule_callable = rule
        else:
            try:
                rule_callable = import_string(rule)
            except ImportError as exc:
                logger.warning("Could not resolve audience rule %r: %s", rule, exc)
                continue
        try:
            if rule_callable(request):
                return True
        except Exception:
            logger.exception("Audience rule %r raised while evaluating", rule)
    return False


class AudienceBlock(DaisieStructBlock):
    """
    Restrict a block to a named audience.

    Audiences are declared in project settings and evaluated at render time.
    """

    audience = blocks.MultipleChoiceBlock(
        choices=get_audience_choices,
        default=[],
        required=False,
        help_text=_("Who can see this content (empty = everyone)."),
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        icon = "group"
        collapsed = True
        form_attrs = {"data-controller": "daisie-audience"}
        form_layout = blocks.BlockGroup(
            children=["audience"],
            heading=_("Limit content to audiences"),
        )


class PageAudienceMixin:
    """Page-level audience gating.

    Composed by ``StyledPageMixin`` (and form pages). Concrete classes supply
    the ``audience`` StreamField and the ``audience_denied``/
    ``audience_denied_destination`` fields.

    When ``audience_denied`` is ``"redirect"``, the destination comes from the
    dotted-path callable in ``WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK`` first, then
    from the page's static ``audience_denied_destination`` link.
    """

    audience_denied = "403"

    def get_audience_denied_hook_url(self, request):
        """Return a per-request denial URL from the configured hook.

        The hook is ``callable(request, page) -> str | None``. It lets a project
        choose a different destination per visitor (for example login for
        anonymous visitors, a dashboard for approved peers and an application
        section for everyone else). A ``None`` or empty result falls through to
        the page's static destination. An exception is logged with page and
        request context and is treated as no hook result, never a 500.
        """
        hook_path = getattr(settings, "WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK", "")
        if not hook_path:
            return ""
        try:
            hook = import_string(hook_path)
        except ImportError:
            logger.error(
                "WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK %r cannot be imported; "
                "falling back to the page destination.",
                hook_path,
            )
            return ""
        try:
            url = hook(request, self)
        except Exception:
            logger.exception(
                "Audience-denied hook %r failed for page %s; falling back to "
                "the page destination.",
                hook_path,
                getattr(self, "pk", None),
            )
            return ""
        return str(url or "")

    def get_audience_denied_url(self, request):
        url = self.get_audience_denied_hook_url(request)
        if url:
            return url
        destination = getattr(self, "audience_denied_destination", None)
        if not destination:
            return ""
        context = {}
        get_context = getattr(self, "get_daisie_context", None)
        if callable(get_context):
            context.update(get_context(request) or {})
        context.setdefault("request", request)
        context.setdefault("page", self)
        context.setdefault("self", self)
        from ..base_blocks.link import link_url

        return link_url(destination, context=context) or ""

    def get_audience_keys(self):
        stream = getattr(self, "audience", None)
        first = stream[0].value if stream else None
        if not first:
            return []
        return list(first.get("audience") or [])

    def page_audience_allowed(self, request):
        return evaluate_audience(self.get_audience_keys(), request)

    def audience_denied_response(self, request):
        if self.audience_denied == "redirect":
            url = self.get_audience_denied_url(request)
            if url:
                response = _audience_denied_redirect(url)
                if response is not None:
                    return response
        if self.audience_denied == "404":
            raise Http404
        from ..errors.handlers import render_error_page

        return render_error_page(request, 403)

    def serve(self, request, *args, **kwargs):
        if not self.page_audience_allowed(request):
            return self.audience_denied_response(request)
        return super().serve(request, *args, **kwargs)
