"""Approval workflow callables for the demo."""

import logging

from datetime import date


logger = logging.getLogger(__name__)


def approve_bread_suggestion(suggestion):
    from breads.models import Bread

    bread, _created = Bread.objects.get_or_create(
        name=suggestion.title,
        defaults={
            "description": suggestion.description,
            "added_on": date.today(),
            "is_available": True,
        },
    )
    bread.tags.set(suggestion.tags.names())
    if suggestion.attachment and not bread.image_id:
        logger.info(
            "Bread %s created from suggestion %s with attachment %s",
            bread.pk,
            suggestion.pk,
            suggestion.attachment,
        )
    return bread
