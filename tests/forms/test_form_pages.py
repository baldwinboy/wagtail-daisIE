from types import SimpleNamespace

import pytest

from django import forms
from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile, UploadedFile
from django.template import Context, Template

from wagtail_daisIE.base_blocks.input_widget import (
    InputWidgetDesignBlock,
    UploadWidgetDesignBlock,
)
from wagtail_daisIE.dynamic.registry import reset_context_models
from wagtail_daisIE.forms.blocks import (
    duplicate_field_names,
    placed_field_names,
)
from wagtail_daisIE.forms.builder import DaisyUIFormBuilder
from wagtail_daisIE.forms.fields import (
    DaisieFieldSelect,
    DaisieFileField,
    DaisieFormField,
    ModelFieldSelect,
)
from wagtail_daisIE.forms.models import DaisieFormPage, FormSubmissionError
from wagtail_daisIE.forms.registry import (
    FIELD_TYPE_MAX_LENGTH,
    get_default_upload_handler,
    get_form_field_type,
    get_form_field_type_choices,
    get_form_field_types,
    get_upload_field_type_keys,
    is_upload_field_type,
    reset_form_field_types,
)
from wagtail_daisIE.forms.widgets_choice import (
    DaisieCheckboxSelectMultiple,
    DaisieRadioSelect,
)
from wagtail_daisIE.forms.widgets_file import AttachmentsFileInput, ImageFileInput
from wagtail_daisIE.widgets import DaisieAutocompleteSelectMultiple


def _tag_choices(field, context):
    return [("a", "Alpha"), ("b", "Bravo")]


def _store_file(*, page, form, field, file, request=None):
    return f"stored:{file.name}"


class _MultipleUploadField(forms.FileField):
    def clean(self, data, initial=None):
        if not data:
            return []
        if isinstance(data, (list, tuple)):
            return [super().clean(item, initial) for item in data]
        return [super().clean(data, initial)]


def _build_multiple_file_field(form_field, options):
    return _MultipleUploadField(required=options.get("required", False))


@pytest.fixture(autouse=True)
def _field_type_registry(settings):
    settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
        "file": {
            "label": "File upload",
            "field": "django.forms.FileField",
            "widget": "django.forms.ClearableFileInput",
            "css": "file-input w-full",
            "is_upload": True,
            "handler": _store_file,
        },
        "multifile": {
            "label": "Multiple files",
            "field": _build_multiple_file_field,
            "is_upload": True,
            "handler": _store_file,
        },
        "upload": {
            "label": "Upload",
            "display": "attachments",
            "multiple": True,
            "is_upload": True,
            "handler": _store_file,
        },
        "image": {
            "label": "Image",
            "display": "image",
            "is_upload": True,
            "handler": _store_file,
        },
        "autocomplete": {
            "label": "Autocomplete",
            "field": "django.forms.MultipleChoiceField",
            "widget": "wagtail_daisIE.widgets.DaisieAutocompleteSelectMultiple",
            "choices": True,
        },
        "tags": {
            "label": "Tags",
            "field": "django.forms.MultipleChoiceField",
            "widget": "wagtail_daisIE.widgets.DaisieAutocompleteSelectMultiple",
            "choices": _tag_choices,
        },
    }
    settings.WAGTAIL_DAISIE_FORM_UPLOAD_HANDLER = ""
    reset_form_field_types()
    yield
    reset_form_field_types()


class _FakeField:
    label = "Name"
    clean_name = "name"
    field_type = "singleline"
    required = True
    choices = ""
    default_value = ""
    help_text = ""


class TestBuilder:
    def test_widget_class_per_field_type(self):
        for field_type, method, expected_class in [
            ("singleline", "create_singleline_field", "input"),
            ("multiline", "create_multiline_field", "textarea"),
            ("dropdown", "create_dropdown_field", "select"),
            ("checkbox", "create_checkbox_field", "checkbox"),
        ]:
            field = _FakeField()
            field.field_type = field_type
            if field_type == "dropdown":
                field.choices = "a,b"
            result = getattr(DaisyUIFormBuilder([]), method)(field, {})
            assert expected_class in result.widget.attrs["class"]

    def test_per_field_design_is_applied(self):
        class _DesignedField(_FakeField):
            def get_input_css(self):
                return "border-primary"

            def get_label_css(self):
                return "text-primary"

        result = DaisyUIFormBuilder([]).create_singleline_field(_DesignedField(), {})
        assert "border-primary" in result.widget.attrs["class"]
        assert result.input_css == "border-primary"
        assert result.label_css == "text-primary"

    def test_registered_field_type_is_built_from_registry(self):
        field = _FakeField()
        field.field_type = "file"
        create = DaisyUIFormBuilder([]).get_create_field_function("file")
        result = create(field, {"label": "Photo", "required": False})
        assert isinstance(result, forms.FileField)
        assert "file-input" in result.widget.attrs["class"]

        field = _FakeField()
        field.field_type = "autocomplete"
        field.choices = "5-10/5"
        create = DaisyUIFormBuilder([]).get_create_field_function("autocomplete")
        result = create(field, {"required": False})
        assert isinstance(result, forms.MultipleChoiceField)
        assert isinstance(result.widget, DaisieAutocompleteSelectMultiple)
        assert list(result.choices) == [("5", "5"), ("10", "10")]

        field = _FakeField()
        field.field_type = "tags"
        create = DaisyUIFormBuilder([]).get_create_field_function("tags")
        result = create(field, {"required": False})
        assert list(result.choices) == [("a", "Alpha"), ("b", "Bravo")]

    def test_choices_callback_is_invoked_exactly_once(self, settings):
        calls = []

        def choices(field, context):
            calls.append((field, context))
            return [("a", "Alpha")]

        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
            "tags": {
                "label": "Tags",
                "field": "django.forms.MultipleChoiceField",
                "widget": "wagtail_daisIE.widgets.DaisieAutocompleteSelectMultiple",
                "choices": choices,
            }
        }
        reset_form_field_types()

        field = _FakeField()
        field.field_type = "tags"
        create = DaisyUIFormBuilder([]).get_create_field_function("tags")
        create(field, {"required": False})

        assert len(calls) == 1
        assert calls[0][0] is field

    def test_zero_argument_choices_callback_is_supported(self, settings):
        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
            "tags": {
                "label": "Tags",
                "field": "django.forms.MultipleChoiceField",
                "widget": "wagtail_daisIE.widgets.DaisieAutocompleteSelectMultiple",
                "choices": lambda: [("a", "Alpha")],
            }
        }
        reset_form_field_types()

        field = _FakeField()
        field.field_type = "tags"
        create = DaisyUIFormBuilder([]).get_create_field_function("tags")
        result = create(field, {"required": False})

        assert list(result.choices) == [("a", "Alpha")]

    def test_registry_factory_is_supported(self):
        field = _FakeField()
        field.field_type = "multifile"
        create = DaisyUIFormBuilder([]).get_create_field_function("multifile")
        result = create(field, {"required": False})
        assert isinstance(result, _MultipleUploadField)

    def test_upload_type_without_field_defaults_to_daisie_file_field(self):
        field = _FakeField()
        field.field_type = "upload"
        create = DaisyUIFormBuilder([]).get_create_field_function("upload")
        result = create(field, {"required": False})
        assert isinstance(result, DaisieFileField)
        assert result.multiple is True
        assert isinstance(result.widget, AttachmentsFileInput)

    def test_image_display_selects_image_widget(self):
        field = _FakeField()
        field.field_type = "image"
        create = DaisyUIFormBuilder([]).get_create_field_function("image")
        result = create(field, {"required": False})
        assert isinstance(result, DaisieFileField)
        assert result.multiple is False
        assert isinstance(result.widget, ImageFileInput)

    def test_widget_design_is_threaded_onto_the_widget(self):
        class _DesignedUpload(_FakeField):
            def get_widget_design(self):
                return {
                    "tray_css": "gap-4",
                    "item_css": "rounded-full",
                    "render": "icon",
                    "fallback": "initials",
                }

        field = _DesignedUpload()
        field.field_type = "upload"
        create = DaisyUIFormBuilder([]).get_create_field_function("upload")
        widget = create(field, {"required": False}).widget
        assert widget.design["render"] == "icon"
        assert widget.design["tray_css"] == "gap-4"


class TestFormDesignChannels:
    def test_builder_threads_all_design_channels(self):
        class _DesignedField(_FakeField):
            def get_input_css(self):
                return "border-primary"

            def get_label_css(self):
                return "text-primary"

            def get_container_css(self):
                return "p-4"

            def get_container_style(self):
                return "background: red"

            def get_choice_options_css(self):
                return "grid grid-cols-2"

            def get_choice_options_style(self):
                return "background: blue"

        result = DaisyUIFormBuilder([]).create_singleline_field(_DesignedField(), {})
        assert result.container_css == "p-4"
        assert result.container_style == "background: red"
        assert result.choice_options_css == "grid grid-cols-2"
        assert result.choice_options_style == "background: blue"

    def test_choice_widgets_are_daisyui_groups(self):
        field = _FakeField()
        field.choices = "a,b"
        builder = DaisyUIFormBuilder([])
        checkboxes = builder.create_checkboxes_field(field, {})
        radio = builder.create_radio_field(field, {})
        assert isinstance(checkboxes.widget, DaisieCheckboxSelectMultiple)
        assert isinstance(radio.widget, DaisieRadioSelect)

    def test_form_page_css_is_empty_without_design(self):
        page = SimpleNamespace(form_design=[])
        assert DaisieFormPage.get_form_css(page) == ""

    def test_form_page_css_uses_design(self):
        page = SimpleNamespace(form_design=[SimpleNamespace(value={"layout": "row"})])
        assert "flex-row" in DaisieFormPage.get_form_css(page)

    def test_upload_widget_design_prefers_upload_design(self):
        field = SimpleNamespace(
            upload_design=[
                SimpleNamespace(
                    value={
                        "render": "icon",
                        "fallback": "initials",
                        "tray": {"layout": "row"},
                    }
                )
            ],
            input_design=[
                SimpleNamespace(value={"render": "avatar", "fallback": "none"})
            ],
        )
        design = DaisieFormField.get_widget_design(field)
        assert design["render"] == "icon"
        assert design["fallback"] == "initials"
        assert design["tray_css"]

    def test_input_design_no_longer_has_upload_children(self):
        assert "tray" not in InputWidgetDesignBlock().child_blocks
        assert "item" not in InputWidgetDesignBlock().child_blocks
        assert "tray" in UploadWidgetDesignBlock().child_blocks
        assert "item" in UploadWidgetDesignBlock().child_blocks

    def test_multi_checkbox_renders_labels_and_help_text(self):
        class _ChoiceForm(forms.Form):
            choices = forms.MultipleChoiceField(
                choices=[("a", "Alpha"), ("b", "Bravo")],
                widget=DaisieCheckboxSelectMultiple(attrs={"class": "checkbox"}),
                help_text="Pick some",
            )

        _ChoiceForm.base_fields["choices"].choice_options_css = "grid grid-cols-2"
        form = _ChoiceForm()
        html = Template('{% include "wagtail_daisIE/forms/form_field.html" %}').render(
            Context({"field": form["choices"]})
        )
        assert html.count('type="checkbox"') == 2
        assert "Alpha" in html and "Bravo" in html
        assert "Pick some" in html
        assert "grid grid-cols-2" in html

    def test_single_checkbox_renders_help_text(self):
        class _CheckboxForm(forms.Form):
            agree = forms.BooleanField(help_text="Required to continue")

        form = _CheckboxForm()
        html = Template('{% include "wagtail_daisIE/forms/form_field.html" %}').render(
            Context({"field": form["agree"]})
        )
        assert "Required to continue" in html

    def test_radio_group_renders_labels_and_help_text(self):
        class _RadioForm(forms.Form):
            choice = forms.ChoiceField(
                choices=[("a", "Alpha"), ("b", "Bravo")],
                widget=DaisieRadioSelect(attrs={"class": "radio"}),
                help_text="Pick one",
            )

        form = _RadioForm()
        html = Template('{% include "wagtail_daisIE/forms/form_field.html" %}').render(
            Context({"field": form["choice"]})
        )
        assert html.count('type="radio"') == 2
        assert "Pick one" in html


class TestUploadFieldTypes:
    def test_get_upload_field_type_keys(self):
        keys = get_upload_field_type_keys()
        assert "file" in keys and "image" in keys
        assert "singleline" not in keys


CONFIG = {"member": {"label": "Member", "model": "auth.User"}}


@pytest.fixture(autouse=True)
def _registry(settings):
    settings.WAGTAIL_DAISIE_CONTEXT_MODELS = CONFIG
    reset_context_models()
    yield
    reset_context_models()


class _DummyPage:
    instance_model = "member"
    require_approval = True
    approval_field = "is_active"

    def get_model_field_map(self):
        return {"display_name": "first_name"}


class _FakeForm:
    cleaned_data = {
        "display_name": "Ada",
        "username": "ada",
        "email": "ada@example.com",
        "ignored": "not a field",
    }


class _FakeForm2(_FakeForm):
    cleaned_data = {
        "display_name": "Bob",
        "username": "bob",
        "email": "bob@example.com",
    }


@pytest.mark.django_db
class TestInstanceCreation:
    def test_creates_instance_with_and_without_approval(self):
        result = DaisieFormPage.create_instance_from_submission(
            _DummyPage(), _FakeForm()
        )
        assert result is not None
        assert result.username == "ada"
        assert result.first_name == "Ada"
        assert result.is_active is False

        page = _DummyPage()
        page.require_approval = False
        second = DaisieFormPage.create_instance_from_submission(page, _FakeForm2())
        assert second.username == "bob" and second.is_active is True

        # M2M/taggit values are set after save rather than passed to model().
        from django.contrib.auth.models import Group

        group = Group.objects.create(name="testers")

        class _GroupForm(_FakeForm):
            cleaned_data = {
                "display_name": "Dan",
                "username": "dan",
                "email": "d@e.com",
                "groups": [group.pk],
            }

        page = _DummyPage()
        page.require_approval = False
        third = DaisieFormPage.create_instance_from_submission(page, _GroupForm())
        assert third is not None
        assert list(third.groups.values_list("name", flat=True)) == ["testers"]

        # Edit mode updates the bound instance in place.
        from django.contrib.auth import get_user_model

        user = get_user_model().objects.create(username="carol")

        class _UpdateForm(_FakeForm):
            cleaned_data = {
                "display_name": "Carol",
                "username": "carol",
                "email": "c@e.com",
            }

        updated = DaisieFormPage.update_instance_from_submission(
            _DummyPage(), _UpdateForm(), user
        )
        assert updated.pk == user.pk
        assert user.first_name == "Carol"


@pytest.mark.django_db
class TestInstanceFailure:
    """A failed save raises instead of looking like success (FM-1)."""

    @staticmethod
    def _bad_form(**overrides):
        class _BadForm(_FakeForm):
            cleaned_data = {
                "display_name": "Ada",
                "username": "ada",
                "email": "ada@example.com",
                "date_joined": object(),  # invalid datetime -> save() fails
                **overrides,
            }

        return _BadForm()

    def test_create_failure_raises(self):
        page = _DummyPage()
        page.require_approval = False

        with pytest.raises(FormSubmissionError):
            DaisieFormPage.create_instance_from_submission(page, self._bad_form())

    def test_update_failure_raises_and_leaves_instance_unchanged(self, caplog):
        from django.contrib.auth import get_user_model
        from django.db import transaction

        user = get_user_model().objects.create(username="carol")

        # A failed ``save()`` marks the surrounding transaction as broken, so
        # the caller's atomic block (as in ``process_form_submission``) rolls
        # back to a savepoint.
        with pytest.raises(FormSubmissionError):
            with transaction.atomic():
                DaisieFormPage.update_instance_from_submission(
                    _DummyPage(), self._bad_form(), user
                )

        assert "Failed to update auth.User" in caplog.text
        stored = get_user_model()._default_manager.get(pk=user.pk)
        assert stored.first_name == ""

    def test_unknown_instance_model_raises(self):
        page = _DummyPage()
        page.instance_model = "missing"
        page.require_approval = False

        with pytest.raises(FormSubmissionError):
            DaisieFormPage.create_instance_from_submission(page, _FakeForm())

    def test_unset_instance_model_is_a_noop(self):
        page = _DummyPage()
        page.instance_model = ""

        assert DaisieFormPage.create_instance_from_submission(page, _FakeForm()) is None

    def test_process_submission_rolls_back_on_instance_failure(self):
        """The submission row must not survive a failed instance write."""
        from wagtail.contrib.forms.models import FormSubmission

        page = _DummyPage()
        page.require_approval = False

        class _Submission:
            pk = 1

        class _Manager:
            created = 0

            def create(self, **kwargs):
                _Manager.created += 1
                return _Submission()

        page.get_submission_class = lambda: SimpleNamespace(objects=_Manager())
        page.get_submission_form_data = lambda form: {"display_name": "Ada"}
        page.save_instance_from_submission = lambda form, submission=None: (
            DaisieFormPage.create_instance_from_submission(page, form, submission)
        )

        with pytest.raises(FormSubmissionError):
            DaisieFormPage.process_form_submission(page, self._bad_form())

        # ``transaction.atomic()`` re-raised, so nothing was committed.
        assert _Manager.created == 1
        assert not FormSubmission.objects.exists()


def _child(block_type, value):
    return SimpleNamespace(block_type=block_type, value=value)


class _Body(list):
    pass


class _TitleForm(forms.Form):
    title = forms.CharField()
    notes = forms.CharField(required=False)


class TestPlacement:
    def test_placed_and_duplicate_field_names(self):
        body = _Body(
            [
                _child("header", {"text": "Hi"}),
                _child("form_field", "title"),
                _child("form_field", ""),
                _child("rich_text", {"text": "…"}),
                _child("form_field", "description"),
            ]
        )
        assert placed_field_names(body) == ["title", "description"]

        duplicates = _Body(
            [
                _child("form_field", "title"),
                _child("header", {}),
                _child("form_field", "title"),
                _child("form_field", "notes"),
                _child("form_field", "title"),
                _child("form_field", "notes"),
            ]
        )
        assert duplicate_field_names(duplicates) == ["title", "notes"]


class TestFieldTypeRegistry:
    def test_choices_include_defaults_and_registered_types(self):
        choices = dict(get_form_field_type_choices())
        assert "singleline" in choices
        assert "file" in choices and "multifile" in choices
        assert "autocomplete" in choices and "tags" in choices

    def test_lookup_and_upload_flag(self):
        assert get_form_field_type("file") is not None
        assert get_form_field_type("missing") is None
        assert is_upload_field_type("file") is True
        assert is_upload_field_type("singleline") is False
        assert is_upload_field_type("missing") is False

    def test_keys_fit_the_field_type_column(self):
        model_max = DaisieFormField._meta.get_field("field_type").max_length
        assert model_max == FIELD_TYPE_MAX_LENGTH
        for key in get_form_field_types():
            assert len(key) <= FIELD_TYPE_MAX_LENGTH

    def test_upload_spec_parses_display_and_multiple(self, settings):
        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
            "files": {
                "label": "Files",
                "display": "attachments",
                "multiple": True,
                "is_upload": True,
                "handler": _store_file,
            }
        }
        reset_form_field_types()
        spec = get_form_field_type("files")
        assert spec.display == "attachments"
        assert spec.multiple is True

    def test_unknown_display_warns_and_falls_back(self, settings, caplog):
        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {"x": {"display": "nope"}}
        reset_form_field_types()
        with caplog.at_level("WARNING"):
            get_form_field_types()
        assert "unknown display" in caplog.text
        assert get_form_field_type("x").display == "default"

    def test_validators_resolve_callables_and_paths(self, settings):
        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
            "x": {
                "validators": [
                    _store_file,
                    "wagtail_daisIE.forms.registry.get_default_upload_handler",
                ],
                "collection_validators": [_tag_choices],
            }
        }
        reset_form_field_types()
        spec = get_form_field_type("x")
        assert spec.resolved_validators == [_store_file, get_default_upload_handler]
        assert spec.resolved_collection_validators == [_tag_choices]

    def test_unresolvable_validator_fails_closed(self, settings):
        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
            "x": {"validators": ["not.a.real.validator"]}
        }
        reset_form_field_types()
        with pytest.raises(ImproperlyConfigured):
            _ = get_form_field_type("x").resolved_validators

    def test_overlong_key_warns(self, settings, caplog):
        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
            "a" * (FIELD_TYPE_MAX_LENGTH + 1): {
                "field": "django.forms.FileField",
                "is_upload": True,
                "handler": _store_file,
            }
        }
        reset_form_field_types()
        with caplog.at_level("WARNING"):
            get_form_field_types()
        assert "longer than" in caplog.text


class _UploadField:
    label = "Photo"
    clean_name = "photo"
    field_type = "file"
    is_upload = True


class _MultiUploadField(_UploadField):
    field_type = "multifile"


class _UploadPage:
    instance_model = ""
    _daisie_request = None

    def __init__(self, fields):
        self._fields = fields

    def get_form_fields(self):
        return self._fields

    get_upload_handler = DaisieFormPage.get_upload_handler
    get_submission_form_data = DaisieFormPage.get_submission_form_data
    _store_upload = DaisieFormPage._store_upload


def _upload_form(value):
    return SimpleNamespace(cleaned_data={"photo": value, "title": "x"})


class TestUploadSubmission:
    def test_handler_result_is_stored_in_form_data(self):
        page = _UploadPage([_UploadField()])
        data = page.get_submission_form_data(
            _upload_form(SimpleUploadedFile("a.txt", b"hi"))
        )
        assert data == {"photo": "stored:a.txt", "title": "x"}

    def test_empty_value_skips_handler(self):
        page = _UploadPage([_UploadField()])
        assert page.get_submission_form_data(_upload_form(None))["photo"] is None

    def test_multiple_files_call_handler_per_file(self):
        page = _UploadPage([_MultiUploadField()])
        data = page.get_submission_form_data(
            _upload_form(
                [
                    SimpleUploadedFile("a.txt", b"a"),
                    SimpleUploadedFile("b.txt", b"b"),
                ]
            )
        )
        assert data["photo"] == ["stored:a.txt", "stored:b.txt"]

    def test_mixed_reference_and_upload_only_stores_new_files(self):
        page = _UploadPage([_MultiUploadField()])
        data = page.get_submission_form_data(
            _upload_form(["stored:a.txt", SimpleUploadedFile("b.txt", b"b")])
        )
        assert data["photo"] == ["stored:a.txt", "stored:b.txt"]

    def test_reference_string_is_not_sent_to_handler(self):
        page = _UploadPage([_UploadField()])
        data = page.get_submission_form_data(_upload_form("stored:x.txt"))
        assert data["photo"] == "stored:x.txt"

    def test_missing_handler_raises(self, settings):
        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
            "file": {
                "label": "File upload",
                "field": "django.forms.FileField",
                "is_upload": True,
            }
        }
        reset_form_field_types()
        page = _UploadPage([_UploadField()])
        with pytest.raises(ImproperlyConfigured):
            page.get_submission_form_data(
                _upload_form(SimpleUploadedFile("a.txt", b"hi"))
            )

    def test_global_default_handler_is_used(self, settings):
        settings.WAGTAIL_DAISIE_FORM_FIELD_TYPES = {
            "file": {
                "label": "File upload",
                "field": "django.forms.FileField",
                "is_upload": True,
            }
        }
        settings.WAGTAIL_DAISIE_FORM_UPLOAD_HANDLER = _store_file
        reset_form_field_types()
        page = _UploadPage([_UploadField()])
        data = page.get_submission_form_data(
            _upload_form(SimpleUploadedFile("a.txt", b"hi"))
        )
        assert data["photo"] == "stored:a.txt"

    def test_page_handler_override_is_used(self):
        class _OverridePage(_UploadPage):
            def get_upload_handler(self, field, form=None):
                return lambda **kwargs: "overridden"

        page = _OverridePage([_UploadField()])
        data = page.get_submission_form_data(
            _upload_form(SimpleUploadedFile("a.txt", b"hi"))
        )
        assert data["photo"] == "overridden"


class TestDaisieFileField:
    def test_single_returns_file(self):
        upload = SimpleUploadedFile("a.txt", b"hi")
        assert DaisieFileField().clean(upload) is upload

    def test_multiple_returns_list(self):
        a = SimpleUploadedFile("a.txt", b"a")
        b = SimpleUploadedFile("b.txt", b"b")
        assert DaisieFileField(multiple=True).clean([a, b]) == [a, b]

    def test_multiple_empty_not_required(self):
        assert DaisieFileField(multiple=True, required=False).clean([]) == []

    def test_multiple_required_empty_raises(self):
        with pytest.raises(ValidationError):
            DaisieFileField(multiple=True, required=True).clean([])

    def test_per_file_validator_runs_per_item(self):
        seen = []
        field = DaisieFileField(multiple=True, validators=[seen.append])
        a = SimpleUploadedFile("a.txt", b"a")
        b = SimpleUploadedFile("b.txt", b"b")
        field.clean([a, b])
        assert seen == [a, b]

    def test_per_file_validator_error_surfaces(self):
        def reject(file):
            raise ValidationError("nope")

        with pytest.raises(ValidationError):
            DaisieFileField(validators=[reject]).clean(
                SimpleUploadedFile("a.txt", b"a")
            )

    def test_collection_validator_receives_list(self):
        seen = []
        field = DaisieFileField(multiple=True, collection_validators=[seen.append])
        a = SimpleUploadedFile("a.txt", b"a")
        field.clean([a])
        assert seen == [[a]]

    def test_reference_strings_pass_through(self):
        seen = []
        field = DaisieFileField(multiple=True, validators=[seen.append])
        result = field.clean(["stored:a.txt", SimpleUploadedFile("b.txt", b"b")])
        assert result[0] == "stored:a.txt"
        assert isinstance(result[1], UploadedFile)
        assert len(seen) == 1 and isinstance(seen[0], UploadedFile)


def test_choice_options_legacy_scroll_is_upgraded_to_size_scroll():
    from wagtail_daisIE.base_blocks.design import ChoiceOptionsDesignBlock

    block = ChoiceOptionsDesignBlock()
    assert "scroll" not in block.child_blocks
    value = block.to_python(
        {
            "layout_design": {"layout": "grid", "columns": "2"},
            "scroll": "overflow-x-auto",
        }
    )

    assert "scroll" not in dict(value)
    assert value["size"]["scroll"] == "overflow-x-auto"


def test_choice_options_max_height_defaults_to_vertical_scroll():
    field = SimpleNamespace(
        choice_options=[
            SimpleNamespace(value={"size": {"height": {"max_height": "max-h-48"}}})
        ]
    )

    css = DaisieFormField.get_choice_options_css(field)

    assert "max-h-48" in css
    assert "overflow-y-auto" in css


def test_choice_options_explicit_overflow_is_preserved():
    field = SimpleNamespace(
        choice_options=[
            SimpleNamespace(
                value={
                    "size": {
                        "height": {"max_height": "max-h-48"},
                        "scroll": "overflow-x-auto",
                    }
                }
            )
        ]
    )

    css = DaisieFormField.get_choice_options_css(field)

    assert "overflow-x-auto" in css
    assert "overflow-y-auto" not in css


class _LayoutField:
    label = "Name"
    clean_name = "name"
    field_type = "singleline"
    required = True
    choices = ""
    default_value = ""
    help_text = "Help"
    errors = []

    def get_field_layout_context(self):
        return {
            "field_layout_configured": True,
            "field_layout_css": "flex flex-row grow",
            "field_label_css": "order-first",
            "field_label_hidden": False,
            "field_input_css": "order-none",
            "field_help_css": "order-last",
            "field_help_hidden": False,
            "field_error_css": "order-last",
            "field_error_hidden": False,
        }

    def get_choice_options_context(self):
        return {}


class _ChoiceField(_LayoutField):
    """Checkbox group with a choice-layout context shared by the tests below."""

    label = "Choices"
    clean_name = "choices"
    field_type = "checkboxes"
    choices = "a,b"
    option_input_css = "sr-only order-first"
    option_input_hidden = False
    option_label_css = "order-last"
    option_label_hidden = False

    def get_field_layout_context(self):
        return {
            "field_layout_configured": True,
            "field_layout_css": "flex flex-row grow",
            "field_label_css": "order-first",
            "field_label_hidden": False,
            "field_input_css": "order-none",
            "field_help_css": "order-last",
            "field_help_hidden": False,
            "field_error_css": "",
            "field_error_hidden": False,
        }

    def get_choice_options_context(self):
        return {
            "option_layout_configured": True,
            "option_input_css": self.option_input_css,
            "option_input_hidden": self.option_input_hidden,
            "option_label_css": self.option_label_css,
            "option_label_hidden": self.option_label_hidden,
        }


class TestFormFieldLayout:
    def test_text_input_layout_renders_part_wrappers(self):
        field = _LayoutField()
        django_field = DaisyUIFormBuilder([]).create_singleline_field(
            field,
            {"label": "Name", "help_text": "Help", "required": True},
        )
        form = forms.Form()
        form.fields["name"] = django_field
        bound = form["name"]
        html = Template('{% include "wagtail_daisIE/forms/form_field.html" %}').render(
            Context({"field": bound})
        )
        assert 'data-daisie-field-part="label"' in html
        assert 'data-daisie-field-part="input"' in html
        assert 'data-daisie-field-part="help"' in html
        assert "order-first" in html
        assert "order-none" in html
        assert "order-last" in html

    def test_single_checkbox_hidden_label_uses_aria_label(self):
        class _CheckboxField(_LayoutField):
            label = "Agree"
            clean_name = "agree"
            field_type = "checkbox"

            def get_field_layout_context(self):
                ctx = _LayoutField.get_field_layout_context(self)
                ctx["field_label_hidden"] = True
                return ctx

        field = _CheckboxField()
        django_field = DaisyUIFormBuilder([]).create_checkbox_field(field, {})
        assert django_field.widget.attrs.get("aria-label") == "Agree"
        form = forms.Form()
        form.fields["agree"] = django_field
        bound = form["agree"]
        html = Template('{% include "wagtail_daisIE/forms/form_field.html" %}').render(
            Context({"field": bound})
        )
        assert 'data-daisie-field-part="input"' in html
        assert 'data-daisie-field-part="label"' not in html
        assert 'aria-label="Agree"' in html

    def test_choice_group_layout_renders_group_and_option_parts(self):
        field = _ChoiceField()
        django_field = DaisyUIFormBuilder([]).create_checkboxes_field(field, {})
        assert getattr(django_field.widget, "option_layout_configured", False) is True
        form = forms.Form()
        form.fields["choices"] = django_field
        bound = form["choices"]
        html = Template('{% include "wagtail_daisIE/forms/form_field.html" %}').render(
            Context({"field": bound})
        )
        assert 'data-daisie-field-part="label"' in html
        assert 'data-daisie-field-part="input"' in html
        assert 'data-daisie-option-part="input"' in html
        assert 'data-daisie-option-part="label"' in html
        assert "sr-only" in html

    def test_hidden_option_label_omits_label_and_sets_aria(self):
        class _HiddenLabelField(_ChoiceField):
            option_input_css = "order-first"
            option_label_hidden = True

        field = _HiddenLabelField()
        django_field = DaisyUIFormBuilder([]).create_checkboxes_field(field, {})
        form = forms.Form()
        form.fields["choices"] = django_field
        bound = form["choices"]
        html = Template('{% include "wagtail_daisIE/forms/form_field.html" %}').render(
            Context({"field": bound})
        )
        assert 'data-daisie-option-part="label"' not in html
        assert 'aria-label="a"' in html or 'aria-label="b"' in html

    def test_no_layout_keeps_legacy_markup(self):
        field = forms.CharField(required=True, label="Name")
        form = forms.Form()
        form.fields["name"] = field
        bound = form["name"]
        html = Template('{% include "wagtail_daisIE/forms/form_field.html" %}').render(
            Context({"field": bound})
        )
        assert "data-daisie-field-part" not in html
        assert "<fieldset" in html


def test_field_select_docstrings_describe_the_single_select_contract():
    assert "get_field_choices" in (DaisieFieldSelect.__doc__ or "")
    assert "active context model" in (ModelFieldSelect.__doc__ or "")


class TestModelFieldSelect:
    def test_renders_one_select_for_active_model(self, settings):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "member": {
                "label": "Member",
                "model": "auth.User",
            }
        }
        from wagtail_daisIE.context import set_current_model_key
        from wagtail_daisIE.dynamic.registry import reset_context_models

        reset_context_models()
        set_current_model_key("member")
        try:
            widget = ModelFieldSelect(empty_label="Use the field name")
            html = widget.render("model_field", "", attrs={"id": "id_model_field"})
        finally:
            from wagtail_daisIE.context import set_current_model_key

            set_current_model_key("")
            reset_context_models()

        assert html.count("<select") == 1
        assert 'data-controller="daisie-model-field-select"' in html
        assert 'data-daisie-model-field-empty-label="Use the field name"' in html
        assert "data-w-rules" not in html
        assert "hidden" not in html
        assert "username" in html
        assert "email" in html

    def test_edit_page_hook_sets_active_model_key(self, monkeypatch):
        from wagtail_daisIE import wagtail_hooks
        from wagtail_daisIE.context import get_current_model_key, set_current_model_key
        from wagtail_daisIE.dynamic.registry import reset_context_models
        from wagtail_daisIE.forms.models import DaisieFormPage

        monkeypatch.setattr(wagtail_hooks, "_form_page_fields", lambda page: [])
        reset_context_models()
        set_current_model_key("")
        try:
            # DaisieFormPage is abstract; the hook only reads attributes, so
            # bypass model initialisation instead of creating a concrete model.
            page = DaisieFormPage.__new__(DaisieFormPage)
            page.instance_model = "member"
            wagtail_hooks._set_form_fields_before_edit_page(None, page)
            assert get_current_model_key() == "member"
        finally:
            set_current_model_key("")
            reset_context_models()

    def test_no_active_model_renders_empty_select(self, settings):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "member": {
                "label": "Member",
                "model": "auth.User",
            }
        }
        from wagtail_daisIE.context import set_current_model_key
        from wagtail_daisIE.dynamic.registry import reset_context_models

        reset_context_models()
        set_current_model_key("")
        try:
            widget = ModelFieldSelect(empty_label="Use the field name")
            html = widget.render("model_field", "", attrs={"id": "id_model_field"})
        finally:
            from wagtail_daisIE.context import set_current_model_key

            set_current_model_key("")
            reset_context_models()

        assert html.count("<select") == 1
        assert "username" not in html

    def test_missing_value_gets_missing_option(self, settings):
        settings.WAGTAIL_DAISIE_CONTEXT_MODELS = {
            "member": {
                "label": "Member",
                "model": "auth.User",
            }
        }
        from wagtail_daisIE.context import set_current_model_key
        from wagtail_daisIE.dynamic.registry import reset_context_models

        reset_context_models()
        set_current_model_key("member")
        try:
            widget = ModelFieldSelect(empty_label="Use the field name")
            html = widget.render(
                "model_field", "missing_field", attrs={"id": "id_model_field"}
            )
        finally:
            from wagtail_daisIE.context import set_current_model_key

            set_current_model_key("")
            reset_context_models()

        assert "missing_field (not a field on this model" in html
