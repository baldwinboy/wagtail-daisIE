"""Session basket actions for the demo (a cart parallel).

Registered in ``WAGTAIL_DAISIE_ACTIONS`` and used by the demo's action buttons.
"""

from django.shortcuts import redirect


SESSION_KEY = "bread_basket"


def _basket_ids(request):
    # The asset publisher renders pages with a session-less request, so guard
    # against a missing session rather than raising during context resolution.
    session = getattr(request, "session", None)
    if session is None:
        return []
    return list(session.get(SESSION_KEY, []))


def _back(request, flag=""):
    url = request.META.get("HTTP_REFERER") or "/"
    if not url.startswith(("/", f"{request.scheme}://{request.get_host()}")):
        url = "/"
    if flag:
        url = f"{url}{'&' if '?' in url else '?'}{flag}"
    return url


def basket_items(request, page=None):
    from breads.models import Bread

    ids = _basket_ids(request)
    if not ids:
        return Bread.objects.none()
    return Bread.objects.filter(pk__in=ids)


def basket_count(request, page=None):
    return len(_basket_ids(request))


def basket_add(request, data):
    from breads.models import Bread

    try:
        pk = int(data.get("target", ""))
    except (TypeError, ValueError):
        pk = None
    if pk and Bread.objects.filter(pk=pk).exists():
        ids = _basket_ids(request)
        if pk not in ids and getattr(request, "session", None) is not None:
            ids.append(pk)
            request.session[SESSION_KEY] = ids
    return redirect(_back(request, "basket_added=1"))


def basket_remove(request, data):
    try:
        pk = int(data.get("target", ""))
    except (TypeError, ValueError):
        pk = None
    session = getattr(request, "session", None)
    if session is not None:
        session[SESSION_KEY] = [i for i in _basket_ids(request) if i != pk]
    return redirect(_back(request, "basket_removed=1"))


def basket_clear(request, data):
    session = getattr(request, "session", None)
    if session is not None:
        session[SESSION_KEY] = []
    return redirect(_back(request, "basket_cleared=1"))
