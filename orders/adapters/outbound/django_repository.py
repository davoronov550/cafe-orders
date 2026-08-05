"""Django ORM implementation of ``OrderRepositoryPort``.

Translates between the domain and the database. Business rules stay in the
domain; this adapter only persists and queries. ``total_price`` is stored as a
denormalised column kept correct on every write (computed from the domain
entity), so revenue queries stay cheap.
"""

from __future__ import annotations

from typing import Optional

from django.db import transaction

from orders.application.ports.repositories import OrderRepositoryPort
from orders.domain.entities import Order
from orders.domain.exceptions import OrderNotFound
from orders.domain.value_objects import OrderStatus

from .mappers import to_domain
from .orm import OrderItemModel, OrderModel


class DjangoOrderRepository(OrderRepositoryPort):
    """Persist and query orders via the Django ORM."""

    def add(self, order: Order) -> Order:
        with transaction.atomic():
            model = OrderModel.objects.create(
                table_number=order.table_number,
                status=order.status.value,
                total_price=order.total_price,
            )
            self._replace_items(model, order)
        return self.get(model.pk)

    def get(self, order_id: int) -> Order:
        model = self._get_model(order_id)
        return to_domain(model)

    def update(self, order: Order) -> Order:
        if order.id is None:
            raise OrderNotFound(order.id)
        model = self._get_model(order.id)
        with transaction.atomic():
            model.table_number = order.table_number
            model.status = order.status.value
            model.total_price = order.total_price
            model.save(update_fields=["table_number", "status", "total_price"])
            model.items.all().delete()
            self._replace_items(model, order)
        return self.get(order.id)

    def delete(self, order_id: int) -> None:
        deleted, _ = OrderModel.objects.filter(pk=order_id).delete()
        if not deleted:
            raise OrderNotFound(order_id)

    def list(
        self,
        *,
        table_number: Optional[int] = None,
        status: Optional[OrderStatus] = None,
    ) -> list[Order]:
        queryset = OrderModel.objects.prefetch_related("items")
        if table_number is not None:
            queryset = queryset.filter(table_number=table_number)
        if status is not None:
            queryset = queryset.filter(status=status.value)
        return [to_domain(model) for model in queryset.order_by("id")]

    # -- helpers -----------------------------------------------------------

    @staticmethod
    def _get_model(order_id: int) -> OrderModel:
        try:
            return OrderModel.objects.prefetch_related("items").get(pk=order_id)
        except OrderModel.DoesNotExist as exc:
            raise OrderNotFound(order_id) from exc

    @staticmethod
    def _replace_items(model: OrderModel, order: Order) -> None:
        OrderItemModel.objects.bulk_create(
            [
                OrderItemModel(order=model, name=item.name, price=item.price)
                for item in order.items
            ]
        )
