import itertools

import pytest

from django.core import mail
from django.urls import reverse

from wagtail_daisIE.notifications.admin import campaign_recipient_emails
from wagtail_daisIE.notifications.models import (
    Audience,
    AudienceMember,
    CampaignRecipient,
    EmailCampaign,
    EmailTemplate,
)


pytestmark = pytest.mark.django_db

_seq = itertools.count()


def _template():
    template = EmailTemplate.objects.create(
        name=f"Campaign template {next(_seq)}",
        subject="Hello",
        content=[
            {
                "type": "text",
                "value": {
                    "text": "Hi {{ recipient.email }}",
                    "design": {},
                    "audience": {},
                },
            }
        ],
    )
    return template


def _campaign(**kwargs):
    defaults = {
        "name": f"Campaign {next(_seq)}",
        "template": _template(),
        "status": EmailCampaign.Status.DRAFT,
    }
    defaults.update(kwargs)
    return EmailCampaign.objects.create(**defaults)


def _manual_audience(*emails):
    audience = Audience.objects.create(name=f"Audience {next(_seq)}")
    for email in emails:
        AudienceMember.objects.create(audience=audience, email=email)
    return audience


def _emails(campaign):
    return sorted(campaign_recipient_emails(campaign))


class TestRecipientModes:
    def test_no_sources_sends_to_nobody(self):
        assert campaign_recipient_emails(_campaign()) == []

    def test_one_user_as_audience(self):
        audience = _manual_audience("one@example.com")
        campaign = _campaign()
        campaign.audiences.set([audience])

        assert _emails(campaign) == ["one@example.com"]

    def test_many_users_as_audience(self):
        audience = _manual_audience("a@example.com", "b@example.com")
        campaign = _campaign()
        campaign.audiences.set([audience])

        assert _emails(campaign) == ["a@example.com", "b@example.com"]

    def test_one_audience_and_many_audiences(self):
        first = _manual_audience("a@example.com", "b@example.com")
        second = _manual_audience("b@example.com", "c@example.com")
        campaign = _campaign()
        campaign.audiences.set([first, second])

        # Deduplicated by lower-cased address.
        assert _emails(campaign) == ["a@example.com", "b@example.com", "c@example.com"]

    def test_direct_email_recipient(self):
        campaign = _campaign()
        CampaignRecipient.objects.create(campaign=campaign, email="direct@example.com")

        assert _emails(campaign) == ["direct@example.com"]

    def test_direct_user_recipient(self, django_user_model):
        user = django_user_model.objects.create(
            username="direct", email="direct-user@example.com"
        )
        campaign = _campaign()
        CampaignRecipient.objects.create(campaign=campaign, user=user)

        assert _emails(campaign) == ["direct-user@example.com"]

    def test_all_users(self, django_user_model):
        django_user_model.objects.create(username="u1", email="u1@example.com")
        django_user_model.objects.create(username="u2", email="u2@example.com")
        django_user_model.objects.create(
            username="inactive", email="inactive@example.com", is_active=False
        )
        campaign = _campaign(send_to_all_users=True)

        emails = campaign_recipient_emails(campaign)
        assert "u1@example.com" in emails
        assert "u2@example.com" in emails
        assert "inactive@example.com" not in emails

    def test_all_users_combined_with_audience_dedupes(self, django_user_model):
        django_user_model.objects.create(username="u1", email="shared@example.com")
        audience = _manual_audience("shared@example.com")
        campaign = _campaign(send_to_all_users=True)
        campaign.audiences.set([audience])

        assert _emails(campaign).count("shared@example.com") == 1


class TestCampaignRecipientValidation:
    def test_requires_exactly_one_of_user_or_email(self, django_user_model):
        from django.core.exceptions import ValidationError

        user = django_user_model.objects.create(username="x", email="x@example.com")
        campaign = _campaign()

        empty = CampaignRecipient(campaign=campaign)
        with pytest.raises(ValidationError):
            empty.clean()

        both = CampaignRecipient(campaign=campaign, user=user, email="y@example.com")
        with pytest.raises(ValidationError):
            both.clean()

        only_email = CampaignRecipient(campaign=campaign, email="z@example.com")
        only_email.clean()


class TestCampaignSendView:
    def _url(self, campaign):
        return reverse(
            "wagtailsnippets_wagtail_daisIE_notifications_emailcampaign:campaign_send",
            args=[campaign.pk],
        )

    def test_requires_change_permission(self, client):
        campaign = _campaign()
        response = client.get(self._url(campaign))
        assert response.status_code in {302, 403}

    def test_get_shows_recipient_count(self, admin_client):
        audience = _manual_audience("a@example.com", "b@example.com")
        campaign = _campaign()
        campaign.audiences.set([audience])

        response = admin_client.get(self._url(campaign))

        assert response.status_code == 200
        assert response.context["recipient_count"] == 2

    def test_post_sends_and_records(self, admin_client):
        audience = _manual_audience("a@example.com", "b@example.com")
        campaign = _campaign()
        campaign.audiences.set([audience])

        response = admin_client.post(self._url(campaign), follow=False)

        assert response.status_code == 302
        assert len(mail.outbox) == 2
        campaign.refresh_from_db()
        assert campaign.status == EmailCampaign.Status.SENT
        assert campaign.sent_count == 2


class TestSendFailureState:
    def test_unexpected_failure_marks_failed(self, monkeypatch):
        audience = _manual_audience("a@example.com")
        campaign = _campaign(status=EmailCampaign.Status.SCHEDULED)
        campaign.audiences.set([audience])

        import wagtail_daisIE.notifications.campaigns as campaigns

        def _boom(**kwargs):
            raise RuntimeError("unexpected")

        monkeypatch.setattr(campaigns, "_deliver", _boom)

        with pytest.raises(RuntimeError):
            campaigns.send_campaign(campaign)

        campaign.refresh_from_db()
        assert campaign.status == EmailCampaign.Status.FAILED
