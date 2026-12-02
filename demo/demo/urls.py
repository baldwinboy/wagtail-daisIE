from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from search import views as search_views
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.contrib.sitemaps.views import sitemap
from wagtail.documents import urls as wagtaildocs_urls


urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    path("accounts/", include("allauth.urls")),
    path("newsletter/", include("wagtail_daisIE.notifications.urls")),
    path("daisie/tailwind/", include("wagtail_daisIE.tailwindcss.urls")),
    path("daisie/", include("wagtail_daisIE.dynamic.urls")),
    path("", include("wagtail_daisIE.favicon.urls")),
    path("sitemap.xml", sitemap),
    path("search/", search_views.search, name="search"),
]

handler403 = "wagtail_daisIE.errors.handlers.handler403"
handler404 = "wagtail_daisIE.errors.handlers.handler404"
handler500 = "wagtail_daisIE.errors.handlers.handler500"


if settings.DEBUG:
    from django.conf.urls.static import static
    from django.contrib.staticfiles.urls import staticfiles_urlpatterns

    # Serve static and media files from development server
    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

urlpatterns = urlpatterns + [
    # For anything not caught by a more specific rule above, hand over to
    # Wagtail's page serving mechanism. This should be the last pattern in
    # the list:
    path("", include(wagtail_urls)),
    # Alternatively, if you want Wagtail pages to be served from a subpath
    # of your site, rather than the site root:
    #    path("pages/", include(wagtail_urls)),
]
