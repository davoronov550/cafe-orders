"""URL routes for the REST API inbound adapter."""

from __future__ import annotations

from django.urls import path

from . import views

app_name = "orders_api"

urlpatterns = [
    path("orders/", views.OrderListCreateView.as_view(), name="list"),
    path("orders/revenue/", views.RevenueView.as_view(), name="revenue"),
    path("orders/<int:order_id>/", views.OrderDetailView.as_view(), name="detail"),
    path(
        "orders/<int:order_id>/status/",
        views.OrderStatusView.as_view(),
        name="change_status",
    ),
]
