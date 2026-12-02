from django.urls import reverse

from wagtail_daisIE.help import _visible_sections


def _guide_pages():
    return [page for section in _visible_sections() for page in section["pages"]]


def test_guide_index_renders(admin_client):
    response = admin_client.get(reverse("wagtail_daisIE:guide"))
    assert response.status_code == 200
    assert b"DaisyUI Editor Guide" in response.content


def test_every_guide_page_renders(admin_client):
    pages = _guide_pages()
    assert pages
    for page in pages:
        response = admin_client.get(
            reverse("wagtail_daisIE:guide-page", args=[page["slug"]])
        )
        assert response.status_code == 200, page["slug"]
        assert b"<h1" in response.content, page["slug"]


def test_every_guide_cross_link_resolves(admin_client):
    """Guide links must point at published guide pages, not dead slugs."""
    import re

    from django.urls import reverse

    known = {page["slug"] for page in _guide_pages()}
    pattern = re.compile(r'href="([^"]*/guide/[^"]*)"')

    for page in _guide_pages():
        response = admin_client.get(
            reverse("wagtail_daisIE:guide-page", args=[page["slug"]])
        )
        for href in pattern.findall(response.content.decode()):
            slug = href.rstrip("/").rsplit("/", 1)[-1]
            if not slug or slug == "guide":
                continue
            assert slug in known, f"{page['slug']} links to missing guide {slug}"


def test_block_reference_howto_slugs_exist():
    """Every block-reference "how to use these" link must resolve."""
    from wagtail_daisIE.help_reference import GROUP_HOWTO

    known = {page["slug"] for page in _guide_pages()}
    missing = {group: slug for group, slug in GROUP_HOWTO.items() if slug not in known}
    assert missing == {}
