"""Use case: create a new order."""

from __future__ import annotations

from orders.application.dto import CreateOrderInput
from orders.application.ports.repositories import OrderRepositoryPort
from orders.domain.entities import Order
from orders.domain.exceptions import InvalidOrderData


class CreateOrder:
    """Create an order with a pending status and a computed total."""

    def __init__(self, repository: OrderRepositoryPort) -> None:
        self._repository = repository

    def execute(self, data: CreateOrderInput) -> Order:
        if not data.items:
            raise InvalidOrderData("Заказ должен содержать хотя бы одно блюдо")

        order = Order(table_number=data.table_number)
        for item in data.items:
            order = order.with_item(item.name, item.price)

        return self._repository.add(order)
