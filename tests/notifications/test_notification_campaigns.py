import itertools

from datetime import datetime, timedelta
from smtplib import SMTPException

import pytest

from django.core.mail import EmailMultiAlternatives
from django.core.management import call_command
from django.template.exceptions import TemplateSyntaxError
from django.utils import timezone

from wagtail_daisIE.models import DaisyUITheme
from wagtail_daisIE.notifications.campaigns import (
    add_months,
    next_run_after,
    send_campaign,
)
from wagtail_daisIE.notifications.models import (
    Audience,
    AudienceMember,
    CampaignRecipientLog,
    EmailCampaign,
    EmailTemplate,
)


pytestmark = pytest.mark.django_db

_template_seq = itertools.count()


def _template():
    theme, _created = DaisyUITheme.objects.get_or_create(
        name="campaign-theme", defaults={"default": True}
    )
    template = EmailTemplate.objects.create(
        name=f"Campaign email {next(_template_seq)}",
        subject="Hello {{ payload.name }}",
    )
    template.email_theme = theme
    template.content = [
        {
            "type": "section",
            "value": {
                "design": {},
                "content": [
                    {
                        "type": "text",
                        "value": {
                            "text": "Hi {{ recipient.email }} {{ unsubscribe_url }}",
                            "design": {},
                        },
                    }
                ],
            },
        }
    ]
    template.save()
    return template


def _audience():
    audience = Audience.objects.create(name=f"Campaign audience {next(_template_seq)}")
    AudienceMember.objects.create(audience=audience, email="ada@example.com")
    AudienceMember.objects.create(audience=audience, email="bob@example.com")
    return audience


def _campaign(**kwargs):
    audiences = kwargs.pop("audiences", None)
    if audiences is None:
        audiences = [_audience()]
    defaults = {
        "name": "Welcome",
        "template": _template(),
        "status": EmailCampaign.Status.SCHEDULED,
        "scheduled_at": timezone.now() - timedelta(minutes=5),
    }
    defaults.update(kwargs)
    campaign = EmailCampaign.objects.create(**defaults)
    campaign.audiences.set(audiences)
    return campaign


class TestSend:
    def test_sends_and_dry_run(self, mailoutbox):
        campaign = _campaign()
        stats = send_campaign(campaign)
        assert stats["sent"] == 2 and len(mailoutbox) == 2
        campaign.refresh_from_db()
        assert campaign.status == EmailCampaign.Status.SENT
        assert campaign.sent_count == 2
        assert CampaignRecipientLog.objects.filter(campaign=campaign).count() == 2

        dry = _campaign(name="Dry")
        mailoutbox.clear()
        stats = send_campaign(dry, dry_run=True)
        assert stats["sent"] == 2 and mailoutbox == []
        dry.refresh_from_db()
        assert dry.status == EmailCampaign.Status.SCHEDULED

    def test_already_sent_and_force(self, mailoutbox):
        campaign = _campaign()
        send_campaign(campaign)
        mailoutbox.clear()
        assert send_campaign(campaign)["status"] == "already-sent"
        assert mailoutbox == []
        assert send_campaign(campaign, force=True)["sent"] == 2
        assert len(mailoutbox) == 2

    def test_delivery_errors_are_recorded(self, monkeypatch):
        campaign = _campaign()

        def fail_send(self, *args, **kwargs):
            raise SMTPException("smtp down")

        monkeypatch.setattr(EmailMultiAlternatives, "send", fail_send)
        stats = send_campaign(campaign)

        assert stats["failed"] == 2
        assert stats["sent"] == 0
        assert (
            CampaignRecipientLog.objects.filter(
                campaign=campaign, status=CampaignRecipientLog.Status.FAILED
            ).count()
            == 2
        )

    def test_template_errors_are_recorded(self, monkeypatch):
        campaign = _campaign()

        def fail_render(self, **kwargs):
            raise TemplateSyntaxError("bad template")

        monkeypatch.setattr(EmailTemplate, "render", fail_render)
        stats = send_campaign(campaign)

        assert stats["failed"] == 2
        assert stats["sent"] == 0

    def test_unexpected_errors_propagate(self, monkeypatch):
        campaign = _campaign()

        def explode(self, **kwargs):
            raise RuntimeError("boom")

        monkeypatch.setattr(EmailTemplate, "render", explode)

        with pytest.raises(RuntimeError):
            send_campaign(campaign)

    def test_recurrence_and_next_run(self, mailoutbox):
        campaign = _campaign(recurrence=EmailCampaign.Recurrence.WEEKLY)
        scheduled_at = campaign.scheduled_at
        send_campaign(campaign)
        campaign.refresh_from_db()
        assert campaign.status == EmailCampaign.Status.SCHEDULED
        assert campaign.scheduled_at > scheduled_at

        base = datetime(2026, 1, 31, 12, 0)
        assert next_run_after(base, EmailCampaign.Recurrence.DAILY) == (
            base + timedelta(days=1)
        )
        assert next_run_after(base, EmailCampaign.Recurrence.WEEKLY) == (
            base + timedelta(weeks=1)
        )
        assert next_run_after(base, EmailCampaign.Recurrence.MONTHLY).month == 2
        assert next_run_after(base, EmailCampaign.Recurrence.NONE) is None
        assert add_months(datetime(2026, 1, 31), 1) == datetime(2026, 2, 28)
        assert add_months(datetime(2026, 12, 15), 1) == datetime(2027, 1, 15)


class TestCommand:
    def test_send_campaigns_dry_run(self, capsys, mailoutbox):
        campaign = _campaign(name="Due campaign")
        call_command("send_campaigns", "--dry-run")
        assert "[dry-run]" in capsys.readouterr().out
        assert mailoutbox == []
        campaign.refresh_from_db()
        assert campaign.status == EmailCampaign.Status.SCHEDULED


class TestMultiAudience:
    def test_overlapping_audiences_are_deduplicated(self, mailoutbox):
        audience = _audience()
        campaign = _campaign(audiences=[audience, audience])
        stats = send_campaign(campaign)
        assert stats["sent"] == 2
        assert len(mailoutbox) == 2

    def test_distinct_audiences_are_unioned(self, mailoutbox):
        a1 = _audience()
        a2 = Audience.objects.create(name=f"Second {next(_template_seq)}")
        AudienceMember.objects.create(audience=a2, email="carol@example.com")
        campaign = _campaign(audiences=[a1, a2])
        stats = send_campaign(campaign)
        assert stats["sent"] == 3
        assert len(mailoutbox) == 3

    def test_empty_audiences_send_nothing(self, mailoutbox):
        campaign = _campaign(audiences=[])
        stats = send_campaign(campaign)
        assert stats["total"] == 0
        assert stats["sent"] == 0
        assert mailoutbox == []


class TestUnsubscribeContext:
    def test_manual_member_gets_unsubscribe_url(self, mailoutbox):
        audience = _audience()
        campaign = _campaign(audiences=[audience])
        send_campaign(campaign)
        assert any(
            "unsubscribe/"
            in (m.body + (m.alternatives[0][0] if m.alternatives else ""))
            for m in mailoutbox
        )

    def test_provider_mapping_and_safety(self, settings, mailoutbox):
        def provider(recipient):
            if isinstance(recipient, str) and recipient == "ada@example.com":
                return {"unsubscribe_url": "https://example.com/u/ada", "extra": "x"}
            if recipient == "bob@example.com":
                return "https://example.com/u/bob"
            if recipient == "carol@example.com":
                raise RuntimeError("boom")
            return None

        from wagtail_daisIE.notifications import campaigns

        campaigns.get_unsubscribe_provider = lambda: provider

        audience = _audience()
        AudienceMember.objects.create(audience=audience, email="carol@example.com")
        campaign = _campaign(audiences=[audience])
        send_campaign(campaign)
        bodies = [m.body for m in mailoutbox]
        assert any("https://example.com/u/ada" in b for b in bodies)
        assert any("https://example.com/u/bob" in b for b in bodies)


class TestUnsubscribeView:
    def test_deactivates_member(self):
        audience = _audience()
        member = audience.members.first()
        from wagtail_daisIE.notifications.campaigns import get_unsubscribe_url

        url = get_unsubscribe_url(member)
        path = url
        if "://" in path:
            path = "/" + path.split("://", 1)[1].split("/", 3)[-1]
        if not path.startswith("/"):
            path = "/" + path
        from django.test import Client

        client = Client()
        response = client.get(path)
        assert response.status_code == 200
        member.refresh_from_db()
        assert member.is_active is False

    def test_invalid_token_is_safe(self):
        from django.test import Client

        client = Client()
        response = client.get("/notifications/unsubscribe/not-a-token/")
        assert response.status_code == 200
