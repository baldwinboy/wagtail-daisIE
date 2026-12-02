import pytest

from django.test import override_settings

from wagtail_daisIE.checks import (
    check_action_fields,
    check_audience_denied_hook,
    check_feed_filters,
)
from wagtail_daisIE.dynamic.actions import get_action_fields
from wagtail_daisIE.dynamic.registry import reset_context_models


# Action presets build input blocks, which touch the theme tables.
pytestmark = pytest.mark.django_db


VALID_ACTIONS = {
    "profile.update": {
        "label": "Update profile",
        "handler": "myapp.actions.update_profile",
        "fields": [
            {
                "type": "input",
                "name": "display_name",
                "label": "Display name",
                "required": True,
            },
            {
                "type": "select",
                "name": "diet",
                "label": "Diet",
                "options": ["Omnivore", "Vegetarian"],
            },
            {
                "type": "checkbox",
                "name": "newsletter",
                "label": "Newsletter",
            },
        ],
    }
}


def _errors(actions):
    with override_settings(WAGTAIL_DAISIE_ACTIONS=actions):
        return check_action_fields(None)


@override_settings(WAGTAIL_DAISIE_ACTIONS=VALID_ACTIONS)
def test_valid_action_fields_are_quiet():
    assert check_action_fields(None) == []
    assert [field["name"] for field in get_action_fields("profile.update")] == [
        "display_name",
        "diet",
        "newsletter",
    ]


@override_settings(
    WAGTAIL_DAISIE_ACTIONS={"legacy": {"label": "Legacy", "handler": "handler"}}
)
def test_action_config_without_fields_is_quiet():
    assert check_action_fields(None) == []
    assert get_action_fields("legacy") == []
    assert get_action_fields("missing") == []


def test_unsupported_type_is_reported():
    errors = _errors(
        {
            "bad": {
                "label": "Bad",
                "handler": "handler",
                "fields": [{"type": "unknown", "name": "x", "label": "X"}],
            }
        }
    )
    assert [error.id for error in errors] == ["wagtail_daisIE.E002"]
    assert "unsupported type" in errors[0].msg


def test_duplicate_names_are_reported():
    errors = _errors(
        {
            "bad": {
                "label": "Bad",
                "handler": "handler",
                "fields": [
                    {"type": "input", "name": "x", "label": "X"},
                    {"type": "input", "name": "x", "label": "X again"},
                ],
            }
        }
    )
    assert [error.id for error in errors] == ["wagtail_daisIE.E002"]
    assert "duplicates field name" in errors[0].msg


def test_missing_options_are_reported():
    errors = _errors(
        {
            "bad": {
                "label": "Bad",
                "handler": "handler",
                "fields": [{"type": "select", "name": "size", "label": "Size"}],
            }
        }
    )
    assert [error.id for error in errors] == ["wagtail_daisIE.E002"]
    assert "needs options" in errors[0].msg


def test_fields_must_be_a_list():
    errors = _errors(
        {
            "bad": {
                "label": "Bad",
                "handler": "handler",
                "fields": {"type": "input"},
            }
        }
    )
    assert [error.id for error in errors] == ["wagtail_daisIE.E002"]
    assert "fields must be a list" in errors[0].msg


def test_unsupported_field_keys_are_reported():
    errors = _errors(
        {
            "bad": {
                "label": "Bad",
                "handler": "handler",
                "fields": [
                    {
                        "type": "input",
                        "name": "x",
                        "label": "X",
                        "option": "typo",
                    }
                ],
            }
        }
    )
    assert [error.id for error in errors] == ["wagtail_daisIE.E002"]
    assert "unsupported keys: option" in errors[0].msg


def _filter_errors(filters):
    with override_settings(
        WAGTAIL_DAISIE_CONTEXT_MODELS={
            "user": {"label": "User", "model": "auth.User", "filters": filters}
        }
    ):
        reset_context_models()
        try:
            return check_feed_filters(None)
        finally:
            reset_context_models()


def test_valid_filter_specs_are_quiet():
    errors = _filter_errors(
        {
            "active": {"type": "boolean", "field": "is_active"},
            "joined": {"type": "date_range", "field": "date_joined"},
            "search": {"type": "search", "fields": ["username", "email"]},
            "sort": {"type": "sort", "field": "username"},
            "autocomplete": {
                "type": "autocomplete",
                "multi": True,
                "field": "username",
                "choice_limit": 10,
            },
            "named": {"type": "choice", "query": "math.sqrt"},
        }
    )
    assert errors == []


def test_filter_with_unknown_type_is_reported():
    errors = _filter_errors({"bad": {"type": "unknown", "field": "username"}})
    assert [error.id for error in errors] == ["wagtail_daisIE.E003"]
    assert "'bad'" in errors[0].msg
    assert "unsupported filter type" in errors[0].msg


def test_filter_with_missing_field_is_reported():
    errors = _filter_errors({"bad": {"type": "choice", "field": "does_not_exist"}})
    assert [error.id for error in errors] == ["wagtail_daisIE.E003"]
    assert "unknown field 'does_not_exist'" in errors[0].msg


def test_search_filter_with_unknown_field_is_reported():
    errors = _filter_errors(
        {"bad": {"type": "search", "fields": ["username", "missing"]}}
    )
    assert [error.id for error in errors] == ["wagtail_daisIE.E003"]
    assert "unknown field 'missing'" in errors[0].msg


def test_filter_without_field_is_reported():
    errors = _filter_errors({"bad": {"type": "choice"}})
    assert [error.id for error in errors] == ["wagtail_daisIE.E003"]
    assert "need 'field'" in errors[0].msg


def test_filter_with_invalid_choice_limit_is_reported():
    errors = _filter_errors(
        {"bad": {"type": "choice", "field": "username", "choice_limit": 0}}
    )
    assert [error.id for error in errors] == ["wagtail_daisIE.E003"]
    assert "'choice_limit' must be a positive integer" in errors[0].msg


def test_filter_query_must_resolve_to_a_callable():
    errors = _filter_errors({"bad": {"type": "choice", "query": "does.not.exist"}})
    assert [error.id for error in errors] == ["wagtail_daisIE.E003"]
    assert "'query' must resolve to a callable" in errors[0].msg


class TestAudienceDeniedHookCheck:
    def test_unset_is_quiet(self):
        with override_settings(WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK=""):
            assert check_audience_denied_hook(None) == []

    def test_valid_hook_is_quiet(self):
        with override_settings(
            WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK="wagtail_daisIE.checks.check_audience_denied_hook"
        ):
            assert check_audience_denied_hook(None) == []

    def test_unimportable_hook_is_reported(self):
        with override_settings(WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK="nope.missing"):
            errors = check_audience_denied_hook(None)
        assert [error.id for error in errors] == ["wagtail_daisIE.E004"]

    def test_non_callable_hook_is_reported(self):
        with override_settings(
            WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK="wagtail_daisIE.__version__"
        ):
            errors = check_audience_denied_hook(None)
        assert [error.id for error in errors] == ["wagtail_daisIE.E004"]

    def test_non_string_hook_is_reported(self):
        with override_settings(WAGTAIL_DAISIE_AUDIENCE_DENIED_HOOK=lambda *a: None):
            errors = check_audience_denied_hook(None)
        assert [error.id for error in errors] == ["wagtail_daisIE.E004"]
