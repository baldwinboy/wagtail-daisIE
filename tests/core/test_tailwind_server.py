import pytest

from wagtail_daisIE.models import DaisyUITheme
from wagtail_daisIE.tailwindcss import compile_css_for_html
from wagtail_daisIE.tailwindcss.compiler import TailwindCompilationError
from wagtail_daisIE.tailwindcss.server import SERVER_CACHE_VERSION


pytestmark = pytest.mark.django_db


@pytest.fixture
def theme():
    from wagtail_daisIE.models import DaisyUIThemeColors

    theme = DaisyUITheme.objects.create(name="server-theme")
    DaisyUIThemeColors.objects.create(theme=theme)
    return theme


@pytest.fixture
def fake_compile(monkeypatch):
    calls = []

    def _compile(stylesheet):
        calls.append(stylesheet)
        return "[class~='p-4']{padding:1rem}"

    from wagtail_daisIE.tailwindcss import compiler

    monkeypatch.setattr(compiler, "compile_input_stylesheet", _compile)
    return calls


class TestCompileCssForHtml:
    def test_includes_theme_variables(self, theme, fake_compile):
        css = compile_css_for_html("<div class='p-4'>x</div>", theme=theme)

        assert '[data-theme="server-theme"]' in css
        assert "--color-primary" in css
        assert "padding:1rem" in css
        assert len(fake_compile) == 1

    def test_all_themes_when_theme_omitted(self, theme, fake_compile):
        css = compile_css_for_html("<div class='p-4'>x</div>")

        assert '[data-theme="server-theme"]' in css

    def test_no_classes_returns_theme_css_without_compiling(self, theme, fake_compile):
        css = compile_css_for_html("<div>plain</div>", theme=theme)

        assert '[data-theme="server-theme"]' in css
        assert fake_compile == []

    def test_output_is_stable(self, theme, fake_compile):
        html = "<div class='p-4 m-2'>x</div>"

        first = compile_css_for_html(html, theme=theme)
        second = compile_css_for_html(html, theme=theme)

        assert first == second

    def test_class_order_does_not_change_the_result(self, theme, fake_compile):
        first = compile_css_for_html("<div class='p-4 m-2'>x</div>", theme=theme)
        second = compile_css_for_html("<div class='m-2 p-4'>x</div>", theme=theme)

        assert first == second

    def test_cache_hit_skips_recompilation(self, theme, fake_compile):
        html = "<div class='p-8'>x</div>"

        compile_css_for_html(html, theme=theme)
        compile_css_for_html(html, theme=theme)

        assert len(fake_compile) == 1

    def test_theme_change_produces_a_new_entry(self, theme, fake_compile):
        html = "<div class='p-8'>x</div>"

        compile_css_for_html(html, theme=theme)
        from wagtail_daisIE.models import DaisyUIThemeColors

        theme.colors.all().delete()
        DaisyUIThemeColors.objects.create(theme=theme, primary="#000000")
        css = compile_css_for_html(html, theme=theme)

        assert "#000000" in css
        assert len(fake_compile) == 2

    def test_compilation_failure_raises_and_caches_nothing(self, theme, monkeypatch):
        from wagtail_daisIE.tailwindcss import compiler

        def _fail(stylesheet):
            raise TailwindCompilationError("boom")

        monkeypatch.setattr(compiler, "compile_input_stylesheet", _fail)

        with pytest.raises(TailwindCompilationError):
            compile_css_for_html("<div class='p-4'>x</div>", theme=theme)

        # A working compiler must be used on the next call, not a cached error.
        monkeypatch.setattr(
            compiler, "compile_input_stylesheet", lambda s: "[class~='p-4']{}"
        )
        assert "p-4" in compile_css_for_html("<div class='p-4'>x</div>", theme=theme)

    def test_oversize_output_raises(self, theme, monkeypatch, settings):
        from wagtail_daisIE.tailwindcss import compiler

        settings.WAGTAIL_DAISIE_TAILWIND_MAX_CSS_BYTES = 16
        monkeypatch.setattr(compiler, "compile_input_stylesheet", lambda s: "x" * 1000)

        with pytest.raises(TailwindCompilationError):
            compile_css_for_html("<div class='p-4'>x</div>", theme=theme)

    def test_non_string_html_raises(self, theme):
        with pytest.raises(TailwindCompilationError):
            compile_css_for_html(None, theme=theme)  # type: ignore[arg-type]

    def test_cache_can_be_disabled(self, theme, fake_compile, settings):
        settings.WAGTAIL_DAISIE_TAILWIND_SERVER_CACHE = False
        html = "<div class='p-12'>x</div>"

        compile_css_for_html(html, theme=theme)
        compile_css_for_html(html, theme=theme)

        assert len(fake_compile) == 2

    def test_public_export(self):
        import wagtail_daisIE.tailwindcss as tailwindcss

        assert "compile_css_for_html" in tailwindcss.__all__
        assert SERVER_CACHE_VERSION
