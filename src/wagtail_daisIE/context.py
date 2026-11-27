import contextvars


_current_theme: contextvars.ContextVar = contextvars.ContextVar(
    "wagtail_daisIE_current_theme", default=None
)


def set_current_theme(theme):
    """Set the DaisyUITheme for the current request/block context."""
    return _current_theme.set(theme)


def reset_current_theme(token):
    _current_theme.reset(token)


def get_current_theme():
    """Return the DaisyUITheme active for widget rendering, or None."""
    return _current_theme.get()


_current_form_fields: contextvars.ContextVar = contextvars.ContextVar(
    "wagtail_daisIE_current_form_fields", default=()
)


def set_current_form_fields(fields):
    """
    Set the form-field choices offered by the ``form_field`` block for the
    current admin request. Each entry is a ``{"name", "label"}`` mapping.
    """
    return _current_form_fields.set(tuple(fields or ()))


def get_current_form_fields():
    """Return the form-field choices active for the current admin request."""
    return list(_current_form_fields.get())


_current_model_fields: contextvars.ContextVar = contextvars.ContextVar(
    "wagtail_daisIE_current_model_fields", default=()
)


def set_current_model_fields(fields):
    """
    Set the editable model-field choices offered by a form field's "Model field"
    dropdown for the current admin request. Each entry is a ``{"name", "label"}``
    mapping.
    """
    return _current_model_fields.set(tuple(fields or ()))


def get_current_model_fields():
    """Return the model-field choices active for the current admin request."""
    return list(_current_model_fields.get())


_current_model_key: contextvars.ContextVar = contextvars.ContextVar(
    "wagtail_daisIE_current_model_key", default=""
)


def set_current_model_key(key):
    """Set the context model key chosen on the page being edited (or "")."""
    return _current_model_key.set(key or "")


def get_current_model_key():
    """Return the context model key active for the current admin request."""
    return _current_model_key.get() or ""


_current_context_model_key: contextvars.ContextVar = contextvars.ContextVar(
    "wagtail_daisIE_current_context_model_key", default=""
)


def set_current_context_model_key(key):
    """Set the context model key chosen on the snippet being edited (or "")."""
    return _current_context_model_key.set(key or "")


def get_current_context_model_key():
    """Return the context model key active for the current admin request."""
    return _current_context_model_key.get() or ""


_current_form_context: contextvars.ContextVar = contextvars.ContextVar(
    "wagtail_daisIE_current_form_context", default=None
)


def set_current_form_context(context):
    """Set the bound instance/context for the form currently being built.

    ``context`` is a ``{"instance": obj_or_None, "context": {key: value}}``
    mapping. Choice callables for registered form-field types read it so their
    options can depend on the bound record (for example a meeting's price tiers).
    """
    return _current_form_context.set(context or {})


def get_current_form_context():
    """Return the bound form context for the current request, or an empty dict."""
    return _current_form_context.get() or {}


def reset_current_form_context(token):
    _current_form_context.reset(token)


_binding_label_cache: contextvars.ContextVar = contextvars.ContextVar(
    "wagtail_daisIE_binding_label_cache", default=None
)


def get_binding_label_cache():
    """Return this request's ``(model, pk) -> object state`` cache."""
    cache = _binding_label_cache.get()
    if cache is None:
        cache = {}
        _binding_label_cache.set(cache)
    return cache


def reset_binding_label_cache():
    """Start a fresh per-request binding label cache."""
    _binding_label_cache.set({})


def theme_from_instance(instance):
    """
    Extract a DaisyUITheme from a Page or Snippet instance.

    Pages carry ``page_theme``; menus carry ``menu_theme``; email templates
    carry ``email_theme``; allauth page overrides carry ``theme``. Any may be
    None. Model classes (as passed to the ``before_create_*`` admin hooks) are
    not instances and resolve to None.
    """
    if instance is None or isinstance(instance, type):
        return None
    for attr in ("page_theme", "menu_theme", "email_theme", "theme"):
        theme = getattr(instance, attr, None)
        if theme is not None:
            return theme
    return None
