# Notifications, bridges and campaigns

`wagtail_daisIE` can send DaisyUI email templates in response to local events
(bridges), and lets admins schedule campaigns to selected audiences. Email
templates themselves are documented in [emails.md](emails.md).

Requires the opt-in `wagtail_daisIE.notifications` app and the
`[notifications]` extra (`pip install "wagtail-daisIE[notifications]"`).

Overview of the admin menu:

* **Emails → Templates** — build and preview `EmailTemplate` snippets.
* **Notifications → Audiences** — lists of recipients.
* **Notifications → Campaigns** — scheduled one-off or recurring sends.
* **Notifications → Allauth emails** — see [allauth.md](allauth.md).

## Placeholders

Every email renders with a context so placeholders become real values:

| Source | Example |
|--------|---------|
| Built-ins | `{{ site.hostname }}`, `{{ now|date:"j F Y" }}`, `{{ recipient.email }}` |
| Bridge / campaign payload | `{{ payload.meeting_title }}`, `{{ payload.url }}` |
| Context models (configured) | `{{ user.first_name }}` |

The **help panel** on the Email template editor lists everything available,
including per-bridge and per-allauth variables, and links to Django's date
filter reference.

Empty values render as an empty string: `None`, empty managers, empty
querysets and empty lists/tuples/sets. Non-empty managers and querysets render
as a readable comma-separated value, so `{{ peer_profile.tags }}` never prints
a manager representation such as `peers.PeerProfile.None`. Existing filters
still run first, e.g. `{{ payload.missing|default:"friend" }}`.

## Bridges

A bridge maps a business event to an email template. Configure it in settings:

```python
# settings.py
WAGTAIL_DAISIE_NOTIFICATION_BRIDGES = {
    "booking_requested": {
        "label": "Booking requested",
        "template": "Booking requested",  # EmailTemplate.name (or template_key)
        "signal": "myapp.signals.booking_requested",
        "sender": "myapp.models.MeetingRequest",  # optional
        "context": "myapp.notifications.booking_context",  # optional
        "recipients": "myapp.notifications.booking_recipients",  # optional
        "placeholders": {"meeting_title": "Meeting title"},  # optional docs
    },
}
```

* **`signal`/`sender`** — a Django `Signal` (and optional sender). `wagtail_daisIE`
  connects a receiver at startup. Omit both when dispatching manually.
* **`context`** — a callable that receives the event `source` and returns a
  mapping exposed as `{{ payload.* }}`. When omitted, the payload is inferred
  from `source["payload"]` or `source["context"]`.
* **`recipients`** — a callable returning recipients (users, user ids, or email
  strings). When omitted, recipients are inferred from
  `payload["recipient_user_ids"]` / `payload["recipients"]`.
* **`placeholders`** — names/descriptions shown in the admin help panel.

A minimal bridge with a rich signal payload needs only `label`, `template`,
`signal` and `sender`.

### Signal source

For Django signals the `source` is a dict like:

```python
{"sender": ..., "instance": ..., "created": ..., **kwargs}
```

### Dispatching manually (custom event buses)

Projects with their own bus call `dispatch` directly:

```python
from wagtail_daisIE.notifications.bridges import dispatch

dispatch(
    "booking_requested",
    source={"payload": log_entry.payload, "instance": log_entry},
    event_ref=log_entry.event_ref,  # optional dedupe key
)
```

`event_ref` is remembered for `WAGTAIL_DAISIE_NOTIFICATION_DEDUPE_TIMEOUT`
seconds (default 3600) so the same event is not sent twice.

### Example: publish a blog post

```python
WAGTAIL_DAISIE_NOTIFICATION_BRIDGES = {
    "blog_post_published": {
        "label": "Blog post published",
        "template": "Blog post published",
        "signal": "wagtail.signals.page_published",
        "sender": "blog.BlogPage",
        "context": "blog.notifications.blog_post_context",
        "recipients": "blog.notifications.newsletter_recipients",
    },
}
```

## Audiences

An **Audience** is a reusable list of recipients. Admins manage them under
**Notifications → Audiences**. There are two kinds:

* **Manual list** — add members, each an existing user **or** a bare email
  address. Newsletter signups add to manual audiences automatically.
* **From audience rules** — select a rule declared in
  `WAGTAIL_DAISIE_AUDIENCE_RULES`.

Audience rules are shared with block/page audience gating. For campaigns (which
have no request) a rule may also declare a `queryset` returning a User queryset:

```python
WAGTAIL_DAISIE_AUDIENCE_RULES = {
    "staff": {
        "label": "Staff members",
        "rule": "myapp.audience.is_staff",  # request -> bool
        "queryset": "myapp.audience.staff_users",  # () -> QuerySet[User]
    },
    "newsletter": {
        "label": "Newsletter subscribers",
        "rule": "myapp.audience.has_newsletter",
    },
}
```

`Audience.get_recipients()` returns users and/or email strings;
`Audience.get_emails()` returns unique email addresses.

## Campaigns

An **Email campaign** sends an `EmailTemplate` to its recipients. Fields:

* **Template** and **Audiences** (multiple).
* **Direct recipients** — an inline list of one-off users or email addresses.
* **Send to all users** — include every active user account.
* **Send mode** — `manual` or `scheduled`.
* **Scheduled at** and **Repeat** (`one-off`, `daily`, `weekly`, `monthly`).
* **Variables** — extra key/value pairs exposed as `{{ payload.<name> }}`.
* **Status** — `draft`, `scheduled`, `sending`, `sent`, `failed`, `cancelled`.

### Recipient modes

`EmailCampaign.get_recipients()` unions three sources, in this order, and removes
duplicates by lower-cased email address:

| Requirement | Configure |
|---|---|
| One user | A **Direct recipient** with that user, or a manual audience with that user |
| Many users | Several **Direct recipients**, or one manual audience with those users |
| One audience | One entry in **Audiences** |
| Many audiences | Several entries in **Audiences** |
| All users | Enable **Send to all users** (active accounts only) |

The sources combine, so you can address an audience and add one extra address
without creating a new audience.

### Sending

Send due campaigns from cron (or a worker):

```bash
python manage.py send_campaigns
```

Options:

```bash
python manage.py send_campaigns --dry-run          # report only
python manage.py send_campaigns --campaign 3       # one campaign
python manage.py send_campaigns --force            # re-send
python manage.py send_campaigns --limit 5
```

Delivery is idempotent: a `CampaignRecipientLog` row exists for every
recipient, so re-running does not resend to addresses already sent (unless
`--force`). Recurring campaigns advance `scheduled_at` after a successful send.

If sending raises unexpectedly, the campaign is marked **failed** rather than
left in **sending**, so it can be retried.

### Sending one campaign from the CMS

Open a campaign and choose **Send now**. The confirmation page shows the
resolved recipient count and a sample of addresses, then sends with the same
idempotent delivery as `send_campaigns --force`. The action requires the
Wagtail permission to change campaigns; sending is logged with the acting user
and the delivery stats.

### Celery

If Celery is installed, a task is available:

```python
from wagtail_daisIE.notifications.tasks import run_scheduled_campaigns

run_scheduled_campaigns.delay()
```

Schedule it with django-celery-beat or your preferred scheduler.

> Unsubscribe links are provided automatically for manual audience members:
> `{{ unsubscribe_url }}` renders a signed link that deactivates the member.
> Rule-based audiences have no member to deactivate, so `unsubscribe_url` is
> empty for those recipients. `AudienceMember.is_active` remains the opt-out
> lever.
>
> A custom per-recipient provider can override or extend this via
> `WAGTAIL_DAISIE_UNSUBSCRIBE_URL_PROVIDER` (dotted path to a callable). It
> receives the recipient (and `campaign`/`bridge`/`source` where available) and
> returns a string or mapping; a string becomes `unsubscribe_url`, a mapping is
> merged into the template context. Missing or failing providers are ignored.

## Newsletter signup

Two blocks post to the built-in subscribe endpoint:

* **Newsletter signup** (content block) — choose a manual audience.
* **Menu → Newsletter** — set **Mode** to *Daisie audience* and pick an
  audience, or keep *External URL*.

Include the subscribe URLs in your project:

```python
# urls.py
(path("newsletter/", include("wagtail_daisIE.notifications.urls")),)
```

The endpoint (`wagtail_daisIE_notifications:subscribe`) is rate-limited and
accepts `email`, `audience` and optional `name`. It responds with JSON to AJAX
requests and redirects otherwise.

The matching unsubscribe endpoint is
`wagtail_daisIE_notifications:unsubscribe` (`newsletter/unsubscribe/<token>/`).
Tokens are signed and expire after 30 days; following a valid link sets the
member's `is_active` to `False`.
