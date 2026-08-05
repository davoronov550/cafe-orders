"""Django admin registrations for the order persistence models."""

from __future__ import annotations

from django.contrib import admin

from orders.adapters.outbound.orm import OrderItemModel, OrderModel


class OrderItemInline(admin.TabularInline):
    model = OrderItemModel
    extra = 1


@admin.register(OrderModel)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "table_number", "status", "total_price", "created_at")
    list_filter = ("status",)
    search_fields = ("id", "table_number")
    readonly_fields = ("total_price", "created_at")
    inlines = [OrderItemInline]
