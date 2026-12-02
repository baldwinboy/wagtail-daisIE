"""CMS one-off sending for email campaigns."""

from __future__ import annotations

import logging

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views import View
from wagtail.admin.views.generic.base import WagtailAdminTemplateMixin
from wagtail.permission_policies.base import ModelPermissionPolicy
from wagtail.snippets.action_menu import ActionMenuItem

from .campaigns import recipient_email, send_campaign
from .models import EmailCampaign


logger = logging.getLogger(__name__)


def _edit_url(campaign) -> str:
    return reverse(
        "wagtailsnippets_wagtail_daisIE_notifications_emailcampaign:edit",
        args=[campaign.pk],
    )


class SendCampaignMenuItem(ActionMenuItem):
    """Edit-view action that opens the campaign send confirmation."""

    name = "send-campaign"
    label = _("Send now")
    icon_name = "mail"
    order = 110

    def is_shown(self, context):
        if not super().is_shown(context):
            return False
        instance = context.get("instance")
        return (
            instance is not None
            and getattr(instance, "pk", None) is not None
            and instance.status != instance.Status.SENDING
        )

    def get_url(self, parent_context):
        return reverse(
            "wagtailsnippets_wagtail_daisIE_notifications_emailcampaign:campaign_send",
            args=[parent_context["instance"].pk],
        )


def campaign_recipient_emails(campaign):
    """Return the deduplicated, non-empty email addresses for ``campaign``."""
    emails = []
    seen = set()
    for recipient in campaign.get_recipients():
        email = recipient_email(recipient).strip()
        key = email.lower()
        if not email or key in seen:
            continue
        seen.add(key)
        emails.append(email)
    return emails


class CampaignSendView(WagtailAdminTemplateMixin, View):
    """Confirm and send one campaign to its resolved recipients."""

    template_name = "wagtail_daisIE/notifications/campaign_send.html"
    page_title = _("Send campaign")
    header_icon = "mail"

    def dispatch(self, request, *args, **kwargs):
        self.campaign = get_object_or_404(EmailCampaign, pk=kwargs["pk"])
        policy = ModelPermissionPolicy(EmailCampaign)
        if not policy.user_has_permission(request.user, "change"):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        emails = campaign_recipient_emails(self.campaign)
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "campaign": self.campaign,
                "recipient_count": len(emails),
                "sample_emails": emails[:10],
                "already_sent": self.campaign.status == EmailCampaign.Status.SENT,
                "cancel_url": _edit_url(self.campaign),
            }
        )
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        stats = send_campaign(self.campaign, force=True)
        messages.success(
            request,
            _("Sent to %(sent)s; %(failed)s failed; %(skipped)s skipped.")
            % {
                "sent": stats["sent"],
                "failed": stats["failed"],
                "skipped": stats["skipped"],
            },
        )
        logger.info(
            "Campaign %s sent from the CMS by user %s: %s",
            self.campaign.pk,
            getattr(request.user, "pk", None),
            stats,
        )
        return redirect(_edit_url(self.campaign))
