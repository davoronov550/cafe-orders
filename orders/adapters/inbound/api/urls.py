"""URL routes for the REST API inbound adapter.

DRF views are wired in Phase 6. Kept as an empty-but-valid urlconf so the
project boots and the routing skeleton is in place.
"""

from __future__ import annotations

from django.urls import path

app_name = "orders_api"

urlpatterns: list = [
    # Phase 6: orders CRUD + search + revenue endpoint
]
