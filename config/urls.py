"""Root URL configuration for the PageNest bookstore."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from apps.core.sitemaps import sitemaps

# Branded admin headers.
admin.site.site_header = "PageNest Administration"
admin.site.site_title = "PageNest Admin"
admin.site.index_title = "Store management"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("catalog/", include("apps.catalog.urls")),
    path("cart/", include("apps.cart.urls")),
    path("orders/", include("apps.orders.urls")),
    path("pod/", include("apps.pod.urls")),
    path("account/", include("apps.accounts.urls")),
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
    # Keep the catch-all CMS page route last so it doesn't shadow others.
    path("pages/", include("apps.pages.urls")),
]

# Custom error handlers.
handler404 = "apps.core.views.handler404"
handler500 = "apps.core.views.handler500"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(
        settings.STATIC_URL, document_root=settings.BASE_DIR / "static"
    )
