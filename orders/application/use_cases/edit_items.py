"""Use case: replace the item list of an existing order."""

from __future__ import annotations

from dataclasses import replace

from orders.application.dto import EditItemsInput
from orders.application.ports.repositories import OrderRepositoryPort
from orders.domain.entities import Order, OrderItem
from orders.domain.exceptions import InvalidOrderData


class EditOrderItems:
    """Replace an order's dishes; total is recomputed, identity/status kept."""

    def __init__(self, repository: OrderRepositoryPort) -> None:
        self._repository = repository

    def execute(self, data: EditItemsInput) -> Order:
        if not data.items:
            raise InvalidOrderData("Заказ должен содержать хотя бы одно блюдо")

        order = self._repository.get(data.order_id)  # raises OrderNotFound
        items = tuple(OrderItem(name=i.name, price=i.price) for i in data.items)
        updated = replace(order, items=items)  # re-validates via __post_init__
        return self._repository.update(updated)
