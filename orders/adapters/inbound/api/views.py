"""REST API inbound adapter (DRF).

APIViews translate HTTP into use-case calls via the composition root. They do
not use ``ModelViewSet``/ORM querysets — persistence stays behind the port.
Domain errors propagate to the custom exception handler (404/400).
"""

from __future__ import annotations

from typing import Optional

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from orders import composition
from orders.application.dto import CreateOrderInput, EditItemsInput, OrderItemInput
from orders.domain.value_objects import OrderStatus

from .serializers import (
    ChangeStatusSerializer,
    CreateOrderSerializer,
    EditItemsSerializer,
    OrderOutputSerializer,
    RevenueSerializer,
)


def _item_dtos(validated_items) -> list[OrderItemInput]:
    return [OrderItemInput(name=i["name"], price=i["price"]) for i in validated_items]


class OrderListCreateView(APIView):
    """GET list (with filters) and POST create."""

    def get(self, request: Request) -> Response:
        status_value = request.query_params.get("status")
        status_filter: Optional[OrderStatus] = (
            OrderStatus.from_value(status_value) if status_value else None
        )
        table_param = request.query_params.get("table_number")
        table_number = int(table_param) if table_param and table_param.isdigit() else None
        search = request.query_params.get("search")

        orders = composition.make_list_orders().execute(
            search=search, status=status_filter, table_number=table_number
        )
        return Response(OrderOutputSerializer(orders, many=True).data)

    def post(self, request: Request) -> Response:
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = composition.make_create_order().execute(
            CreateOrderInput(
                table_number=serializer.validated_data["table_number"],
                items=_item_dtos(serializer.validated_data["items"]),
            )
        )
        return Response(
            OrderOutputSerializer(order).data, status=status.HTTP_201_CREATED
        )


class OrderDetailView(APIView):
    """GET retrieve, PATCH edit items, DELETE remove."""

    def get(self, request: Request, order_id: int) -> Response:
        order = composition.make_get_order().execute(order_id)
        return Response(OrderOutputSerializer(order).data)

    def patch(self, request: Request, order_id: int) -> Response:
        serializer = EditItemsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = composition.make_edit_items().execute(
            EditItemsInput(
                order_id=order_id,
                items=_item_dtos(serializer.validated_data["items"]),
            )
        )
        return Response(OrderOutputSerializer(order).data)

    def delete(self, request: Request, order_id: int) -> Response:
        composition.make_delete_order().execute(order_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class OrderStatusView(APIView):
    """POST change status."""

    def post(self, request: Request, order_id: int) -> Response:
        serializer = ChangeStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = composition.make_change_status().execute(
            order_id, serializer.validated_data["status"]
        )
        return Response(OrderOutputSerializer(order).data)


class RevenueView(APIView):
    """GET total revenue for paid orders."""

    def get(self, request: Request) -> Response:
        report = composition.make_shift_revenue().execute()
        return Response(RevenueSerializer(report).data)
