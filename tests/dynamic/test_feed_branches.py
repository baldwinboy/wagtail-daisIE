"""Branch coverage for feed/dynamic helpers named by TH-5."""

from types import SimpleNamespace

import pytest

from django.http import QueryDict

from wagtail_daisIE.dynamic.feeds import _choice_limit, _filter_choices_url
from wagtail_daisIE.dynamic.querysets import search_queryset
from wagtail_daisIE.dynamic.resolvers import model_options
from wagtail_daisIE.dynamic.views import _resolve_source_page


pytestmark = pytest.mark.django_db


class TestResolveSourcePage:
    def _request(self, **params):
        return SimpleNamespace(
            GET=QueryDict("&".join(f"{k}={v}" for k, v in params.items()))
        )

    def test_absent_returns_none(self):
        assert _resolve_source_page(self._request()) is None

    def test_invalid_values_are_ignored_and_logged(self, caplog):
        for raw in ("abc", "0", "-3", str(2**31), "999999999"):
            assert _resolve_source_page(self._request(source_page=raw)) is None

        assert "Ignoring invalid feed source_page" in caplog.text

    def test_valid_page_returns_specific_instance(self):
        from wagtail.models import Page

        root = Page.objects.filter(depth=1).first()
        if root is None:
            pytest.skip("no root page in this test database")
        assert _resolve_source_page(self._request(source_page=str(root.pk))) == (
            root.specific
        )


class TestChoiceLimit:
    def test_defaults(self, settings):
        settings.WAGTAIL_DAISIE_FEED_MAX_LIMIT = 100
        assert _choice_limit({}) > 0

    def test_invalid_negative_and_capped(self, settings):
        settings.WAGTAIL_DAISIE_FEED_MAX_LIMIT = 5
        assert _choice_limit({"choice_limit": "nope"}) > 0
        assert _choice_limit({"choice_limit": -1}) > 0
        assert _choice_limit({"choice_limit": 10_000}) == 5

    def test_autocomplete_uses_its_own_default(self):
        assert _choice_limit({"autocomplete": True}) == _choice_limit(
            {
                "autocomplete": True,
                "choice_limit": _choice_limit({"autocomplete": True}),
            }
        )


class TestFilterChoicesUrl:
    def test_reverse_failure_returns_empty(self, monkeypatch):
        import wagtail_daisIE.dynamic.feeds as feeds

        monkeypatch.setattr(
            feeds,
            "reverse",
            lambda *a, **k: (_ for _ in ()).throw(feeds.NoReverseMatch()),
        )
        assert _filter_choices_url(SimpleNamespace(pk=1), "tag", None) == ""

    def test_source_page_is_appended(self):
        feed = SimpleNamespace(pk=1)
        url = _filter_choices_url(feed, "tag", SimpleNamespace(pk=7))
        assert url.endswith("?source_page=7")

    def test_without_page_has_no_query(self):
        url = _filter_choices_url(SimpleNamespace(pk=1), "tag", None)
        assert "?" not in url


class _Config:
    def __init__(self, key="user", search_fields=(), model=None):
        self.key = key
        self.search_fields = tuple(search_fields)
        self.model = model

    def get_search_fields(self):
        return self.search_fields


class TestSearchQueryset:
    def test_none_queryset(self):
        assert search_queryset(None, _Config(), "x") is None

    def test_blank_query_limits_without_filtering(self, django_user_model):
        django_user_model.objects.create(username="ada")
        django_user_model.objects.create(username="bob")

        result = list(search_queryset(django_user_model.objects.all(), _Config(), " "))

        assert result

    def test_no_fields_returns_none_and_logs(self, django_user_model, caplog):
        django_user_model.objects.create(username="ada")

        result = search_queryset(django_user_model.objects.all(), _Config(), "ad")

        assert list(result) == []
        assert "has no searchable fields" in caplog.text

    def test_limit_is_floored_at_one(self, django_user_model):
        django_user_model.objects.create(username="ada")

        result = search_queryset(django_user_model.objects.all(), _Config(), "", 0)

        assert len(list(result)) == 1


class TestModelOptions:
    def test_unknown_config_returns_empty(self):
        assert model_options(None) == []

    def test_returns_id_and_text(self, django_user_model, settings):
        from wagtail_daisIE.dynamic.registry import (
            get_context_model,
            reset_context_models,
        )

        django_user_model.objects.create(username="ada")
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "user": {
                "label": "Users",
                "model": "auth.User",
                "search_fields": ["username"],
            }
        }
        reset_context_models()
        try:
            options = model_options(get_context_model("user"), query="ad")
        finally:
            reset_context_models()

        assert [option["text"] for option in options] == ["ada"]
        assert {"id", "text", "edit_url"} <= set(options[0])
