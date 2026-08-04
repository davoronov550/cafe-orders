"""Root URL configuration.

The two inbound adapters are mounted under separate prefixes:

    /            -> web (HTML) adapter
    /api/        -> REST API adapter
    /admin/      -> Django admin
"""

from __future__ import annotations

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("orders.adapters.inbound.api.urls")),
    path("", include("orders.adapters.inbound.web.urls")),
]
