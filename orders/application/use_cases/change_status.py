"""Use case: change an order's status."""

from __future__ import annotations

from orders.application.ports.repositories import OrderRepositoryPort
from orders.domain.entities import Order
from orders.domain.value_objects import OrderStatus


class ChangeStatus:
    """Move an order to a new status, enforcing the domain transition rules."""

    def __init__(self, repository: OrderRepositoryPort) -> None:
        self._repository = repository

    def execute(self, order_id: int, new_status: "OrderStatus | str") -> Order:
        status = OrderStatus.from_value(new_status)  # validates unknown values
        order = self._repository.get(order_id)       # raises OrderNotFound
        updated = order.change_status(status)         # raises InvalidStatusTransition
        return self._repository.update(updated)
