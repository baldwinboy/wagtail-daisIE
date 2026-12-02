"""Sending campaigns: audience resolution, delivery and recurrence."""

from __future__ import annotations

import calendar
import inspect
import logging

from datetime import timedelta
from smtplib import SMTPException

from django.core.mail import EmailMultiAlternatives
from django.core.signing import TimestampSigner
from django.template.exceptions import TemplateDoesNotExist, TemplateSyntaxError
from django.urls import reverse
from django.utils import timezone

from .conf import get_from_email, get_unsubscribe_provider
from .models import AudienceMember, CampaignRecipientLog, EmailCampaign


logger = logging.getLogger(__name__)

#: Per-recipient failures that should be logged and retried later.
DELIVERY_EXCEPTIONS = (
    SMTPException,
    OSError,
    TemplateDoesNotExist,
    TemplateSyntaxError,
)


def recipient_email(recipient):
    if isinstance(recipient, str):
        return recipient
    return getattr(recipient, "email", "") or ""


def add_months(value, months):
    """Return ``value`` advanced by ``months`` calendar months."""
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


def next_run_after(value, recurrence):
    """Return the next scheduled time for a recurrence, or ``None``."""
    if recurrence == EmailCampaign.Recurrence.DAILY:
        return value + timedelta(days=1)
    if recurrence == EmailCampaign.Recurrence.WEEKLY:
        return value + timedelta(weeks=1)
    if recurrence == EmailCampaign.Recurrence.MONTHLY:
        return add_months(value, 1)
    return None


def send_campaign(campaign, *, dry_run=False, force=False):
    """Send ``campaign`` to its audience.

    Returns a stats mapping. Re-sending a campaign that is already ``sent`` is a
    no-op unless ``force`` is set; per-recipient logs keep delivery idempotent.
    """
    campaign = EmailCampaign.objects.get(pk=campaign.pk)
    totals = {"sent": 0, "failed": 0, "skipped": 0, "total": 0, "dry_run": dry_run}

    if campaign.status == EmailCampaign.Status.SENT and not force:
        return {**totals, "status": "already-sent"}

    template = campaign.template
    payload = campaign.get_payload()
    recipients = campaign.get_recipients()
    totals["total"] = len(recipients)

    if not dry_run:
        campaign.status = EmailCampaign.Status.SENDING
        campaign.save(update_fields=["status"])

    try:
        totals = _deliver(
            campaign=campaign,
            template=template,
            payload=payload,
            recipients=recipients,
            totals=totals,
            dry_run=dry_run,
            force=force,
        )
    except Exception:
        # An unexpected failure must not leave the campaign stuck in SENDING.
        logger.exception("Campaign %r failed unexpectedly", campaign.pk)
        if not dry_run:
            campaign.status = EmailCampaign.Status.FAILED
            campaign.save(update_fields=["status"])
        raise
    return totals


def _deliver(*, campaign, template, payload, recipients, totals, dry_run, force):
    """Deliver to each recipient and record the per-recipient outcome."""
    sent = failed = skipped = 0
    for recipient in recipients:
        email = recipient_email(recipient)
        if not email:
            skipped += 1
            continue

        existing = (
            CampaignRecipientLog.objects.filter(
                campaign=campaign, recipient_email=email
            )
            .values_list("status", flat=True)
            .first()
        )
        if existing == CampaignRecipientLog.Status.SENT and not force:
            skipped += 1
            continue

        if dry_run:
            sent += 1
            continue

        try:
            rendered = template.render(
                payload=payload,
                recipient=recipient,
                extra_context=resolve_unsubscribe_context(recipient, campaign=campaign),
            )
            message = EmailMultiAlternatives(
                rendered.subject,
                rendered.text,
                get_from_email(),
                [email],
            )
            if rendered.html:
                message.attach_alternative(rendered.html, "text/html")
            message.send()
        except DELIVERY_EXCEPTIONS as exc:
            logger.warning(
                "Campaign %r delivery failed for %r: %s", campaign.pk, email, exc
            )
            failed += 1
            CampaignRecipientLog.objects.update_or_create(
                campaign=campaign,
                recipient_email=email,
                defaults={
                    "status": CampaignRecipientLog.Status.FAILED,
                    "error": str(exc),
                    "sent_at": None,
                },
            )
            continue

        sent += 1
        CampaignRecipientLog.objects.update_or_create(
            campaign=campaign,
            recipient_email=email,
            defaults={
                "status": CampaignRecipientLog.Status.SENT,
                "error": "",
                "sent_at": timezone.now(),
            },
        )

    totals.update({"sent": sent, "failed": failed, "skipped": skipped})

    if not dry_run:
        campaign.sent_count = sent
        campaign.failed_count = failed
        campaign.last_sent_at = timezone.now()
        if campaign.recurrence != EmailCampaign.Recurrence.NONE and sent and not failed:
            campaign.scheduled_at = next_run_after(
                campaign.scheduled_at or timezone.now(), campaign.recurrence
            )
            campaign.status = EmailCampaign.Status.SCHEDULED
        else:
            campaign.status = EmailCampaign.Status.SENT
        campaign.save(
            update_fields=[
                "sent_count",
                "failed_count",
                "last_sent_at",
                "scheduled_at",
                "status",
            ]
        )
        totals["status"] = campaign.status

    return totals


_UNSUBSCRIBE_SALT = "wagtail_daisIE.unsubscribe"
_UNSUBSCRIBE_MAX_AGE = 60 * 60 * 24 * 30


def _manual_member_for(recipient, *, campaign=None, bridge=None, source=None):
    """Return the manual AudienceMember matching ``recipient``, if any."""
    if campaign is not None:
        from .models import Audience

        for audience in campaign.audiences.filter(is_active=True):
            if audience.kind != Audience.Kind.MANUAL:
                continue
            for member in audience.members.filter(is_active=True):
                if member.user_id and getattr(recipient, "pk", None) == member.user_id:
                    return member
                if (
                    isinstance(recipient, str)
                    and member.email
                    and member.email.lower() == recipient.strip().lower()
                ):
                    return member
                if (
                    getattr(recipient, "email", None)
                    and member.email
                    and member.email.lower() == str(recipient.email).strip().lower()
                ):
                    return member
    if source:
        member_id = (source.get("payload") or source.get("context") or {}).get(
            "audience_member_id"
        )
        if member_id:
            try:
                return AudienceMember.objects.filter(
                    pk=member_id, is_active=True
                ).first()
            except (TypeError, ValueError):
                logger.warning("Ignoring invalid audience member id %r", member_id)
                return None
    return None


def _site_for(campaign=None, bridge=None, source=None):
    from wagtail.models import Site

    if source:
        site = source.get("site")
        if site is not None:
            return site
    return Site.objects.filter(is_default_site=True).first() or Site.objects.first()


def get_unsubscribe_url(member, site=None):
    """Build a signed unsubscribe URL for a manual audience member."""
    if member is None or not getattr(member, "pk", None):
        return ""
    token = TimestampSigner(salt=_UNSUBSCRIBE_SALT).sign(str(member.pk))
    path = reverse("wagtail_daisIE_notifications:unsubscribe", args=[token])
    root = ""
    if site is not None:
        root = getattr(site, "root_url", "") or ""
    if not root:
        from django.conf import settings

        root = getattr(settings, "WAGTAILADMIN_BASE_URL", "") or ""
    return f"{root.rstrip('/')}{path}" if root else path


def _call_provider(provider, recipient, *, campaign=None, bridge=None, source=None):
    kwargs = {"recipient": recipient}
    try:
        signature = inspect.signature(provider)
        params = signature.parameters
        if "campaign" in params:
            kwargs["campaign"] = campaign
        if "bridge" in params:
            kwargs["bridge"] = bridge
        if "source" in params:
            kwargs["source"] = source
        if "recipient" not in params and "user" in params:
            kwargs["user"] = recipient
            del kwargs["recipient"]
    except (TypeError, ValueError):
        pass
    try:
        return provider(**kwargs)
    except TypeError:
        try:
            return provider(recipient)
        except TypeError:
            return provider()


def _normalise_provider_result(result):
    if result is None:
        return {}
    if isinstance(result, str):
        return {"unsubscribe_url": result}
    if isinstance(result, dict):
        return dict(result)
    return {}


def resolve_unsubscribe_context(recipient, *, campaign=None, bridge=None, source=None):
    """Return per-recipient context, including ``unsubscribe_url`` when possible."""
    result = {}
    member = _manual_member_for(
        recipient, campaign=campaign, bridge=bridge, source=source
    )
    if member is not None:
        result["unsubscribe_url"] = get_unsubscribe_url(
            member, site=_site_for(campaign, bridge, source)
        )

    provider = get_unsubscribe_provider()
    if provider is not None:
        try:
            raw = _call_provider(
                provider, recipient, campaign=campaign, bridge=bridge, source=source
            )
        except (AttributeError, KeyError, RuntimeError, TypeError, ValueError):
            logger.exception("Unsubscribe provider failed for %r", recipient)
            raw = None
        result.update(_normalise_provider_result(raw))

    return result


def due_campaigns(now=None):
    """Return scheduled campaigns that are due."""
    now = now or timezone.now()
    return EmailCampaign.objects.filter(
        status=EmailCampaign.Status.SCHEDULED,
        scheduled_at__isnull=False,
        scheduled_at__lte=now,
    )
