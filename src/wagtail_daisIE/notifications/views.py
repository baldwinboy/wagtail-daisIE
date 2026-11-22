"""Public subscribe endpoint for newsletter blocks."""

from __future__ import annotations

from django.contrib import messages
from django.core.cache import cache
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils.html import format_html
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from .forms import SubscribeForm
from .models import AudienceMember


RATE_LIMIT_SECONDS = 60


def _is_async(request):
    return bool(getattr(request, "htmx", False))


def _alert(message, level):
    return HttpResponse(
        format_html('<div class="alert alert-{}" role="alert">{}</div>', level, message)
    )


def _client_ip(request):
    return request.META.get("REMOTE_ADDR", "")


def _redirect_back(request, *, subscribed=False):
    url = request.META.get("HTTP_REFERER") or "/"
    if subscribed:
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}subscribed=1"
    return redirect(url)


@require_POST
def subscribe(request):
    """Add an email address to a manual audience."""
    if not cache.add(
        f"wagtail_daisIE:subscribe:{_client_ip(request)}",
        True,
        timeout=RATE_LIMIT_SECONDS,
    ):
        if _is_async(request):
            return _alert(_("Please wait a moment and try again."), "warning")
        messages.error(request, _("Please wait a moment and try again."))
        return _redirect_back(request)

    form = SubscribeForm(request.POST)
    if not form.is_valid():
        if _is_async(request):
            return _alert(_("Please enter a valid email address."), "error")
        messages.error(request, _("Please enter a valid email address."))
        return _redirect_back(request)

    audience = form.cleaned_data["audience"]
    email = form.cleaned_data["email"].strip().lower()
    member, created = AudienceMember.objects.get_or_create(
        audience=audience,
        email=email,
        defaults={
            "name": form.cleaned_data.get("name", ""),
            "is_active": True,
        },
    )
    if not created and not member.is_active:
        member.is_active = True
        member.save(update_fields=["is_active"])

    if _is_async(request):
        return _alert(_("Thanks! You are subscribed."), "success")

    messages.success(request, _("Thanks! You are subscribed."))
    return _redirect_back(request, subscribed=True)


_UNSUBSCRIBE_SALT = "wagtail_daisIE.unsubscribe"
_UNSUBSCRIBE_MAX_AGE = 60 * 60 * 24 * 30


def unsubscribe(request, token):
    """Deactivate a manual audience member identified by a signed token."""
    member = None
    try:
        unsigned = TimestampSigner(salt=_UNSUBSCRIBE_SALT).unsign(
            token, max_age=_UNSUBSCRIBE_MAX_AGE
        )
        member = AudienceMember.objects.filter(pk=int(unsigned)).first()
    except (BadSignature, SignatureExpired, ValueError, TypeError):
        member = None

    if member is None:
        return render(
            request,
            "wagtail_daisIE/notifications/unsubscribe.html",
            {"valid": False},
        )

    if member.is_active:
        member.is_active = False
        member.save(update_fields=["is_active"])

    return render(
        request,
        "wagtail_daisIE/notifications/unsubscribe.html",
        {"valid": True, "member": member},
    )
