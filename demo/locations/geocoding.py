"""Demo-only reverse geocoding through OpenStreetMap Nominatim."""

from __future__ import annotations

import json
import logging
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.core.cache import cache

logger = logging.getLogger(__name__)

NOMINATIM_URL = "https://nominatim.openstreetmap.org/reverse"
USER_AGENT = "our-care-network-demo/1.0"
CACHE_SECONDS = 86_400


def reverse_geocode(lat: str, long: str) -> str:
    key = f"demo:reverse-geocode:{lat}:{long}"
    cached = cache.get(key)
    if cached is not None:
        return cached

    query = urlencode(
        {
            "format": "jsonv2",
            "lat": lat,
            "lon": long,
            "zoom": 10,
            "addressdetails": 0,
        }
    )
    request = Request(
        f"{NOMINATIM_URL}?{query}",
        headers={"User-Agent": USER_AGENT},
    )

    try:
        with urlopen(request, timeout=3) as response:
            payload = json.load(response)
    except Exception:
        logger.warning("Reverse geocoding failed for %s,%s", lat, long, exc_info=True)
        return ""

    label = str(payload.get("display_name") or "")
    cache.set(key, label, CACHE_SECONDS)
    return label
