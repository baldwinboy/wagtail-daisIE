from types import SimpleNamespace

import pytest

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.test import RequestFactory

from wagtail_daisIE.dynamic.blocks import ContextBindingBlock
from wagtail_daisIE.dynamic.mixins import DaisieContextMixin
from wagtail_daisIE.dynamic.registry import (
    get_context_model,
    get_context_model_choices,
    get_context_models,
    get_context_models_help_state,
    get_context_models_state,
    reset_context_models,
)
from wagtail_daisIE.dynamic.resolvers import (
    ContextBinding,
    object_edit_url,
    resolve_binding,
    resolve_context_models,
    resolve_object,
    resolve_url_kwargs,
    url_for_object,
)
from wagtail_daisIE.dynamic.views import binding_results


pytestmark = pytest.mark.django_db

USER_MODEL = get_user_model()

CONFIG = {
    "owner": {
        "label": "Owner",
        "model": "auth.User",
        "source": "request.user",
        "search_fields": ["username"],
    },
    "target": {
        "label": "Target user",
        "model": "auth.User",
        "source": "url",
        "lookup_field": "pk",
        "search_fields": ["username"],
    },
}


@pytest.fixture(autouse=True)
def _registry(settings):
    settings.WAGTAIL_DAISIE_CONTEXT_MODELS = CONFIG
    reset_context_models()
    yield
    reset_context_models()


@pytest.fixture(autouse=True)
def _reset_binding_cache():
    from wagtail_daisIE.context import reset_binding_label_cache

    reset_binding_label_cache()
    yield
    reset_binding_label_cache()


def _request(user=None, kwargs=None, query=None, routes=None):
    request = RequestFactory().get("/", query or {})
    request.user = user
    request.resolver_match = type("Match", (), {"kwargs": kwargs or {}})()
    if routes is not None:
        request.routable_resolver_match = type("Match", (), {"kwargs": routes})()
    return request


def _binding(**kwargs):
    kwargs.setdefault("key", "target")
    kwargs.setdefault("mode", "url")
    return ContextBinding(**kwargs)


class TestRegistry:
    def test_form_fields_exclude_hides_configured_fields(self, settings):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "owner": {
                "label": "Owner",
                "model": "auth.User",
                "source": "request.user",
                "form_fields_exclude": ["email"],
            },
        }
        reset_context_models()

        names = {field["name"] for field in get_context_model("owner").form_fields()}

        assert "email" not in names
        assert "username" in names

    def test_returns_configured_models_and_choices(self, settings):
        models = get_context_models()
        assert set(models) == {"owner", "target"}
        assert models["owner"].model is USER_MODEL
        assert get_context_model_choices() == [
            ("owner", "Owner"),
            ("target", "Target user"),
        ]

        # Choices are built on demand, not cached at import time.
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {}
        reset_context_models()
        assert get_context_model_choices() == []

    def test_state_marks_automatic_and_url(self, settings):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = CONFIG
        reset_context_models()
        state = get_context_models_state()
        assert state["owner"]["automatic"] is True
        assert state["owner"]["modes"] == ["automatic"]
        assert state["target"]["modes"] == ["url", "fixed"]
        assert state["target"]["fields"]
        assert "url" not in {field["name"] for field in state["target"]["fields"]}

        help_state = get_context_models_help_state()
        assert "url" in {field["name"] for field in help_state["target"]["helpFields"]}
        assert "url" not in {
            field["name"] for field in help_state["owner"]["helpFields"]
        }

    def test_help_fields_include_url_but_form_fields_do_not(self):
        target = get_context_model("target")
        owner = get_context_model("owner")

        assert "url" in {field["name"] for field in target.help_fields()}
        assert "url" not in {field["name"] for field in target.field_docs()}
        assert "url" not in {field["name"] for field in target.form_fields()}

        assert "url" not in {field["name"] for field in owner.help_fields()}


class TestContextModelAllowList:
    def _configure(self, settings, **extra):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "owner": {
                "label": "Owner",
                "model": "auth.User",
                "source": "request.user",
                **extra,
            },
            "target": {
                "label": "Target user",
                "model": "auth.User",
                "source": "url",
                "lookup_field": "pk",
                **extra,
            },
        }
        reset_context_models()

    def test_allow_list_restricts_docs_and_help(self, settings):
        self._configure(settings, fields=["username"])
        owner = get_context_model("owner")
        assert [doc["name"] for doc in owner.field_docs()] == ["username"]
        assert [field["name"] for field in owner.help_fields()] == ["username"]

    def test_empty_allow_list_keeps_full_field_list(self, settings):
        self._configure(settings, fields=[])
        owner = get_context_model("owner")
        names = {doc["name"] for doc in owner.field_docs()}
        assert {"username", "email", "is_active"} <= names

    def test_unknown_names_are_logged_and_ignored(self, settings, caplog):
        self._configure(settings, fields=["username", "does_not_exist"])
        owner = get_context_model("owner")
        assert [doc["name"] for doc in owner.field_docs()] == ["username"]
        assert "names unknown field 'does_not_exist'" in caplog.text

    def test_url_allow_list_keeps_synthetic_url_on_url_models(self, settings):
        self._configure(settings, fields=["url"])
        target = get_context_model("target")
        assert [field["name"] for field in target.help_fields()] == ["url"]
        assert target.field_docs() == []

    def test_url_allow_list_yields_nothing_without_url_source(self, settings):
        self._configure(settings, fields=["url"])
        owner = get_context_model("owner")
        assert owner.field_docs() == []
        assert owner.help_fields() == []


class TestQueryBudget:
    def test_select_related_is_applied_independently_of_prefetch(self, settings):
        from wagtail_daisIE.dynamic.querysets import base_queryset

        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "owner": {
                "label": "Owner",
                "model": "auth.User",
                "source": "request.user",
                "select_related": ["profile"],
                "prefetch_related": ["groups"],
            }
        }
        reset_context_models()
        queryset = base_queryset(get_context_model("owner"))
        assert "profile" in queryset.query.select_related
        assert tuple(queryset._prefetch_related_lookups) == ("groups",)


class TestResolution:
    def test_request_url_and_error_isolation(self):
        user = USER_MODEL.objects.create(username="ada")
        context = resolve_context_models(_request(user=user, kwargs={"pk": user.pk}))
        assert context["owner"] == user
        assert context["target"] == user

        assert resolve_context_models(_request(user=None))["owner"] is None

    def test_mixin_injects_into_context(self):
        user = USER_MODEL.objects.create(username="ada")
        request = _request(user=user)

        class Dummy(DaisieContextMixin):
            context_bindings = None

        assert Dummy().add_daisie_context(request, {})["owner"] == user
        # Existing values are never overwritten.
        assert Dummy().add_daisie_context(request, {"owner": "kept"})["owner"] == "kept"

    def test_resolve_object_dict_attr_and_filters(self):
        assert resolve_object("payload.title", {"payload": {"title": "Bread"}}) == (
            "Bread"
        )

        class Obj:
            name = "Meeting"

        assert resolve_object("meeting.name", {"meeting": Obj()}) == "Meeting"
        assert resolve_object("{{ payload.x|upper }}", {"payload": {"x": "a"}}) == "a"

    def test_url_for_object_variants(self):
        class WithAbsolute:
            def get_absolute_url(self):
                return "/detail/1/"

        class WithUrl:
            url = "https://example.com/x"

        assert url_for_object(WithAbsolute()) == "/detail/1/"
        assert url_for_object(WithUrl()) == "https://example.com/x"
        assert url_for_object("javascript:alert(1)") == ""
        assert url_for_object("/ok/") == "/ok/"

    def test_object_edit_url_degrades_when_get_absolute_url_fails(self, caplog):
        from django.urls import NoReverseMatch

        class Broken:
            def __str__(self):
                return "Broken"

            def get_absolute_url(self):
                raise NoReverseMatch("no route")

        class Missing:
            def __str__(self):
                return "Missing"

            def get_absolute_url(self):
                raise AttributeError("no attribute")

        assert object_edit_url(Broken()) == ""
        assert object_edit_url(Missing()) == ""
        assert object_edit_url(object()) == ""
        assert caplog.text.count("Could not build get_absolute_url()") == 2

        class WithAbsolute:
            def get_absolute_url(self):
                return "/detail/1/"

        assert object_edit_url(WithAbsolute()) == "/detail/1/"

    def test_unexpected_resolution_errors_propagate(self, settings):
        def explode(request, page):
            raise RuntimeError("boom")

        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "owner": {
                "label": "Owner",
                "model": "auth.User",
                "source": explode,
            }
        }
        reset_context_models()

        with pytest.raises(RuntimeError):
            resolve_context_models(_request())

    def test_binding_fixed_and_fallback(self):
        user = USER_MODEL.objects.create(username="ada")
        config = get_context_model("owner")

        fixed = ContextBinding(key="owner", mode="fixed", object_id=user.pk)
        assert resolve_binding(config, fixed, _request()) == user
        missing = ContextBinding(key="owner", mode="fixed", object_id=999999)
        assert resolve_binding(config, missing, _request()) is None

        fallback = ContextBinding(key="owner", mode="automatic", fallback="Guest")
        assert resolve_binding(config, fallback, _request(user=None)) == "Guest"
        assert (
            resolve_binding(config, fallback, _request(user=AnonymousUser())) == "Guest"
        )

    def test_url_lookup_and_queryset_scoping(self, settings):
        user = USER_MODEL.objects.create(username="ada")
        request = _request(user=user, kwargs={"pk": user.pk}, query={"pk": user.pk})
        config = get_context_model("target")
        assert resolve_binding(config, _binding(lookup_in="path"), request) == user
        assert resolve_binding(config, _binding(lookup_in="query"), request) == user

        invalid = _request(query={"pk": "not-a-number"})
        assert resolve_binding(config, _binding(lookup_in="query"), invalid) is None
        pattern = _binding(lookup_in="query", lookup_pattern=r"\d+")
        assert resolve_binding(config, pattern, _request(query={"pk": "abc"})) is None

        # A lookup field the model does not have degrades to None, not an error.
        unknown = _binding(lookup_in="query", lookup_field="does_not_exist")
        assert (
            resolve_binding(config, unknown, _request(query={"does_not_exist": "x"}))
            is None
        )

        page = type("P", (), {"slug": "ada"})()
        assert resolve_url_kwargs(_request(), page=page) == {"slug": "ada"}

        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "target": {
                "label": "Target",
                "model": "auth.User",
                "source": "url",
                "lookup_field": "pk",
                "lookup_in": "query",
                "queryset": lambda request, page: USER_MODEL.objects.filter(
                    is_staff=True
                ),
            }
        }
        reset_context_models()
        staff = USER_MODEL.objects.create(
            username="staff", is_staff=True, is_superuser=True
        )
        scoped = _binding(lookup_in="query")
        assert (
            resolve_binding(
                get_context_model("target"), scoped, _request(query={"pk": staff.pk})
            )
            == staff
        )


class TestBindingResultsEndpoint:
    def _query(self, **extra):
        return {
            "model": "auth.User",
            "target": "#form_fields-0-object_id",
            "panel": "#form_fields-0-panel",
            "limit": "2",
            **extra,
        }

    def test_staff_and_model_guard_and_limit(self):
        staff = USER_MODEL.objects.create(
            username="staff", is_staff=True, is_superuser=True
        )
        USER_MODEL.objects.create(username="match-a")
        USER_MODEL.objects.create(username="match-b")
        content = binding_results(
            _request(user=staff, query=self._query(q="match"))
        ).content.decode()
        assert "match-a" in content or "match-b" in content
        assert "data-daisie-binding-id" in content
        assert "data-w-swap-url-param" not in content

        non_staff = _request(
            user=USER_MODEL.objects.create(username="anon"),
            query=self._query(q="match"),
        )
        non_staff.META["HTTP_X_REQUESTED_WITH"] = "XMLHttpRequest"
        with pytest.raises(PermissionDenied):
            binding_results(non_staff)

        unconfigured = _request(
            user=staff, query=self._query(q="match", model="wagtailcore.Page")
        )
        with pytest.raises(Http404):
            binding_results(unconfigured)

    def test_blank_query_returns_empty(self):
        staff = USER_MODEL.objects.create(
            username="staff", is_staff=True, is_superuser=True
        )
        response = binding_results(_request(user=staff, query=self._query(q="")))
        assert response.content == b""

    def test_one_character_query_returns_empty_without_database_query(
        self, django_assert_num_queries
    ):
        staff = USER_MODEL.objects.create(
            username="staff", is_staff=True, is_superuser=True
        )
        USER_MODEL.objects.create(username="match-a")
        with django_assert_num_queries(0):
            response = binding_results(_request(user=staff, query=self._query(q="m")))
        assert response.content == b""

    def test_results_are_capped(self):
        staff = USER_MODEL.objects.create(
            username="staff", is_staff=True, is_superuser=True
        )
        for index in range(25):
            USER_MODEL.objects.create(username=f"match-{index:02d}")
        content = binding_results(
            _request(user=staff, query=self._query(q="match", limit="100"))
        ).content.decode()
        assert content.count("data-daisie-binding-id") == 20

        content = binding_results(
            _request(user=staff, query=self._query(q="match", limit="0"))
        ).content.decode()
        assert content.count("data-daisie-binding-id") == 1

    def test_results_respect_configured_queryset(self, settings):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "owner": {
                "label": "Owner",
                "model": "auth.User",
                "source": "request.user",
                "search_fields": ["username"],
                "queryset": lambda request, page: USER_MODEL.objects.filter(
                    is_staff=True
                ),
            }
        }
        reset_context_models()
        staff = USER_MODEL.objects.create(
            username="staff", is_staff=True, is_superuser=True
        )
        USER_MODEL.objects.create(username="match-a")
        USER_MODEL.objects.create(username="match-staff", is_staff=True)
        content = binding_results(
            _request(user=staff, query=self._query(q="match"))
        ).content.decode()
        assert "match-staff" in content
        assert "match-a" not in content

    def test_template_has_no_load_on_window_or_current(self):
        from wagtail_daisIE.dynamic.blocks import ContextBindingBlock

        html = ContextBindingBlock().render_form_template()
        assert "load@window->w-swap#submitLazy" not in html
        assert 'name="current"' not in html
        assert 'data-w-swap-wait-value="250"' in html
        assert 'name="limit" value="20"' in html

    def test_invalid_selector_is_rejected(self):
        staff = USER_MODEL.objects.create(
            username="staff", is_staff=True, is_superuser=True
        )
        response = binding_results(
            _request(
                user=staff, query=self._query(q="match", panel="body { color: red }")
            )
        )
        assert response.status_code == 400


class TestSourcePageResolution:
    def test_invalid_and_overflow_values_are_ignored(self, caplog):
        from wagtail_daisIE.dynamic.views import _resolve_source_page

        for raw in ("abc", "-1", str(2**40), "9" * 200):
            request = RequestFactory().get("/", {"source_page": raw})
            assert _resolve_source_page(request) is None
        assert caplog.text.count("Ignoring invalid feed source_page") == 4


class TestContextBindingClean:
    def test_fixed_mode_drops_unknown_instance(self):
        block = ContextBindingBlock()
        value = {"key": "target", "mode": "fixed", "object_id": "999999"}
        with pytest.raises(ValidationError):
            block.clean(value)

    def test_fixed_mode_keeps_existing_instance(self):
        user = USER_MODEL.objects.create(username="staff")
        block = ContextBindingBlock()
        value = {"key": "target", "mode": "fixed", "object_id": str(user.pk)}
        cleaned = block.clean(value)
        assert cleaned["object_id"] == str(user.pk)

    def test_invalid_pattern_is_rejected(self):
        block = ContextBindingBlock()
        value = {"key": "target", "mode": "url", "lookup_pattern": "("}
        with pytest.raises(ValidationError):
            block.clean(value)


class TestContextBindingState:
    def setUp(self):
        from wagtail_daisIE.context import reset_binding_label_cache

        reset_binding_label_cache()

    def test_binding_state_resolves_once_per_request(self, django_assert_num_queries):
        user = USER_MODEL.objects.create(username="staff")
        self.setUp()
        block = ContextBindingBlock()
        value = {"key": "target", "mode": "fixed", "object_id": str(user.pk)}
        with django_assert_num_queries(1):
            first = block.get_form_state(value)
            second = block.get_form_state(value)
        assert first["object_id"] == second["object_id"]

    def test_saved_binding_state_has_title_and_edit_url(self):
        user = USER_MODEL.objects.create(username="staff")
        self.setUp()
        state = ContextBindingBlock().get_form_state(
            {"key": "target", "mode": "fixed", "object_id": str(user.pk)}
        )["object_id"]
        # The title is what the editor sees; the edit URL is best-effort and
        # empty for models without an admin edit route.
        assert state["title"] == "staff"
        assert state["id"] == str(user.pk)
        assert isinstance(state["edit_url"], str)

    def test_new_binding_state_is_blank(self):
        self.setUp()
        state = ContextBindingBlock().get_form_state({"key": "target"})["object_id"]
        assert state == {"id": "", "title": "", "edit_url": ""}

    def test_deleted_binding_state_reports_missing(self):
        self.setUp()
        state = ContextBindingBlock().get_form_state(
            {"key": "target", "mode": "fixed", "object_id": "999999"}
        )["object_id"]
        assert state == {"id": "999999", "title": "", "edit_url": ""}

    def test_out_of_scope_fixed_binding_is_rejected(self, settings):
        user = USER_MODEL.objects.create(username="staff")
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "owner": CONFIG["owner"],
            "target": {
                **CONFIG["target"],
                "queryset": lambda request, page: USER_MODEL.objects.none(),
            },
        }
        reset_context_models()
        block = ContextBindingBlock()
        with pytest.raises(ValidationError):
            block.clean({"key": "target", "mode": "fixed", "object_id": str(user.pk)})

    def test_model_change_clears_the_selection(self):
        user = USER_MODEL.objects.create(username="staff")
        self.setUp()
        block = ContextBindingBlock()
        block.get_form_state(
            {"key": "target", "mode": "fixed", "object_id": str(user.pk)}
        )
        state = block.get_form_state({"key": "owner"})["object_id"]
        assert state["id"] == ""

    def test_binding_cache_resets_between_requests(self, django_assert_num_queries):
        from wagtail_daisIE.context import reset_binding_label_cache

        user = USER_MODEL.objects.create(username="staff")
        self.setUp()
        block = ContextBindingBlock()
        value = {"key": "target", "mode": "fixed", "object_id": str(user.pk)}
        with django_assert_num_queries(1):
            block.get_form_state(value)
        reset_binding_label_cache()
        with django_assert_num_queries(1):
            block.get_form_state(value)


class TestContextBindingFormTemplate:
    def test_renders_panel_combobox_and_rules(self):
        block = ContextBindingBlock()
        html = block.render_form_template()
        assert 'name="panel"' in html
        assert 'class="w-combobox__menu"' in html
        assert "w-swap" in html
        assert "load@window->w-swap#submitLazy" not in html
        assert 'name="current"' not in html
        assert 'data-current-for="__PREFIX__-object_id"' not in html
        assert "__PREFIX__-key" in html
        assert "__PREFIX__-mode" in html

    def test_context_binding_value_widget_renders_hidden_input(self):
        from wagtail_daisIE.dynamic.blocks import ContextBindingValueBlock

        widget = ContextBindingValueBlock().field.widget
        html = widget.render("__NAME__", None, attrs={"id": "__ID__"})
        assert 'type="hidden"' in html
        assert 'name="__NAME__"' in html
        assert 'id="__ID__"' in html


class TestContextModelMetadata:
    def test_runtime_state_is_runtime_only(self):
        state = get_context_models_state()
        assert "fields" in state["owner"]
        assert "formFields" in state["owner"]
        assert "helpFields" not in state["owner"]
        assert "examples" not in state["owner"]
        assert "sourceSummary" not in state["owner"]

    def test_help_state_contains_help_data(self):
        state = get_context_models_help_state()
        assert "helpFields" in state["target"]
        assert "examples" in state["target"]
        assert "sourceSummary" in state["target"]
        assert "formFields" in state["target"]
        assert "filters" in state["target"]
        assert "modelPath" in state["target"]

    def test_runtime_state_is_query_free(self, django_assert_num_queries):
        with django_assert_num_queries(0):
            get_context_models_state()

    def test_metadata_cache_invalidates(self):
        config = get_context_model("owner")
        assert config.field_docs() == config.field_docs()
        assert config._field_docs_cache is not None
        reset_context_models()
        new_config = get_context_model("owner")
        assert new_config is not config
        assert new_config._field_docs_cache is None

    def test_examples_are_limited(self):
        config = get_context_model("target")
        assert len(config.examples(limit=100)) <= 6

    def test_panels_render_detail_only_for_active_model(self):
        from wagtail_daisIE.dynamic.panels import _bound_model_fields as feed_fields
        from wagtail_daisIE.forms.panels import _bound_model_fields as form_fields

        feed_bound = feed_fields(SimpleNamespace(context_model="owner"))
        owners = [model for model in feed_bound["models"] if model["key"] == "owner"][0]
        targets = [model for model in feed_bound["models"] if model["key"] == "target"][
            0
        ]
        assert owners["active"] is True
        assert owners["fields"]
        assert owners["examples"]
        assert targets["active"] is False
        assert targets["fields"] == []
        assert targets["examples"] == []

        page_bound = form_fields(SimpleNamespace(instance_model="owner"))
        owner = [model for model in page_bound["models"] if model["key"] == "owner"][0]
        target = [model for model in page_bound["models"] if model["key"] == "target"][
            0
        ]
        assert owner["active"] is True
        assert owner["fields"]
        assert target["active"] is False
        assert target["fields"] == []


class TestContextModelSearch:
    def test_search_field_names_configured(self, settings):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "owner": {
                "label": "Owner",
                "model": "auth.User",
                "source": "request.user",
                "search_fields": "username",
            }
        }
        reset_context_models()
        config = get_context_model("owner")
        from wagtail_daisIE.dynamic.querysets import search_field_names

        assert search_field_names(config) == ("username",)

    def test_search_field_names_fallback_and_password_safety(self, settings):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "group": {
                "label": "Group",
                "model": "auth.Group",
                "source": "request.user",
                "search_fields": ["name", "password"],
            }
        }
        reset_context_models()
        config = get_context_model("group")
        from wagtail_daisIE.dynamic.querysets import search_field_names

        assert search_field_names(config) == ("name",)

    def test_callable_queryset_signatures(self):
        from wagtail_daisIE.dynamic.querysets import call_with_request_page

        calls = []

        def no_args():
            calls.append("none")
            return "none"

        def one_arg(request):
            calls.append(("one", request))
            return "one"

        def two_args(request, page):
            calls.append(("two", request, page))
            return "two"

        request = object()
        page = object()
        assert call_with_request_page(no_args, request, page) == "none"
        assert call_with_request_page(one_arg, request, page) == "one"
        assert call_with_request_page(two_args, request, page) == "two"
        assert calls == ["none", ("one", request), ("two", request, page)]
