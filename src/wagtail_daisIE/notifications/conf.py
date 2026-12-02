"""Settings access for notification bridges."""

from __future__ import annotations

import logging

from django.conf import settings
from django.utils.module_loading import import_string


logger = logging.getLogger(__name__)


BRIDGES_SETTING = "WAGTAIL_DAISIE_NOTIFICATION_BRIDGES"
FROM_EMAIL_SETTING = "WAGTAIL_DAISIE_NOTIFICATION_FROM_EMAIL"
DEDUPE_TIMEOUT_SETTING = "WAGTAIL_DAISIE_NOTIFICATION_DEDUPE_TIMEOUT"
UNSUBSCRIBE_PROVIDER_SETTING = "WAGTAIL_DAISIE_UNSUBSCRIBE_URL_PROVIDER"

DEFAULT_DEDUPE_TIMEOUT = 3600


def get_bridge_config():
    """Return the raw ``WAGTAIL_DAISIE_NOTIFICATION_BRIDGES`` mapping."""
    return getattr(settings, BRIDGES_SETTING, {}) or {}


def get_from_email():
    """Return the default ``From:`` address for bridge emails."""
    return getattr(settings, FROM_EMAIL_SETTING, None) or settings.DEFAULT_FROM_EMAIL


def get_dedupe_timeout():
    """Return how long ``event_ref`` values are remembered for deduplication."""
    return getattr(settings, DEDUPE_TIMEOUT_SETTING, DEFAULT_DEDUPE_TIMEOUT)


def get_unsubscribe_provider():
    """Return the configured unsubscribe URL provider, or ``None``."""
    path = getattr(settings, UNSUBSCRIBE_PROVIDER_SETTING, None)
    if not path:
        return None
    try:
        return import_string(path)
    except ImportError:
        logger.warning("Could not resolve unsubscribe provider %r", path)
        return None
