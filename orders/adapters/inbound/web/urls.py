"""URL routes for the web (HTML) inbound adapter.

Views are wired in Phase 5. Kept as an empty-but-valid urlconf so the project
boots and the routing skeleton is in place.
"""

from __future__ import annotations

from django.urls import path

app_name = "orders_web"

urlpatterns: list = [
    # Phase 5: list / create / edit / delete / change-status / revenue
]
