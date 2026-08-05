"""DRF serializers for the API inbound adapter.

Plain ``Serializer`` classes (not ``ModelSerializer``): the API speaks to
use cases and domain entities, not the ORM. Input serializers validate and
shape request payloads; output serializers read attributes off domain
``Order`` / ``OrderItem`` dataclasses.
"""

from __future__ import annotations

from decimal import Decimal

from rest_framework import serializers

from orders.domain.value_objects import OrderStatus


# --- Input ----------------------------------------------------------------

class OrderItemInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    price = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0")
    )


class CreateOrderSerializer(serializers.Serializer):
    table_number = serializers.IntegerField(min_value=1)
    items = OrderItemInputSerializer(many=True, allow_empty=False)


class EditItemsSerializer(serializers.Serializer):
    items = OrderItemInputSerializer(many=True, allow_empty=False)


class ChangeStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=OrderStatus.choices())


# --- Output ---------------------------------------------------------------

class OrderItemOutputSerializer(serializers.Serializer):
    name = serializers.CharField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2)


class OrderOutputSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    table_number = serializers.IntegerField()
    items = OrderItemOutputSerializer(many=True)
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    status = serializers.SerializerMethodField()
    status_display = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(allow_null=True)

    def get_status(self, obj) -> str:
        return obj.status.value

    def get_status_display(self, obj) -> str:
        return obj.status.label


class RevenueSerializer(serializers.Serializer):
    total = serializers.DecimalField(max_digits=12, decimal_places=2)
    orders_count = serializers.IntegerField()
