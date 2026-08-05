"""URL routes for the web (HTML) inbound adapter."""

from __future__ import annotations

from django.urls import path

from . import views

app_name = "orders_web"

urlpatterns = [
    path("", views.order_list, name="list"),
    path("orders/new/", views.order_create, name="create"),
    path("orders/<int:order_id>/edit/", views.order_edit, name="edit"),
    path("orders/<int:order_id>/delete/", views.order_delete, name="delete"),
    path("orders/<int:order_id>/status/", views.order_change_status, name="change_status"),
    path("revenue/", views.revenue, name="revenue"),
]
