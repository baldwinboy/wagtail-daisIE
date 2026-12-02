from django import template

from locations.geocoding import reverse_geocode

register = template.Library()


@register.simple_tag
def location_reverse_geocode(lat, long):
    return reverse_geocode(str(lat), str(long))
