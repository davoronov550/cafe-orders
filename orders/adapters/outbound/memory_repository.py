"""In-memory implementation of ``OrderRepositoryPort``.

Used as a fast test double for use-case unit tests and as a lightweight demo
store. It contains no framework dependencies, so use cases can be tested with
zero database setup.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Optional

from orders.application.ports.repositories import OrderRepositoryPort
from orders.domain.entities import Order
from orders.domain.exceptions import OrderNotFound
from orders.domain.value_objects import OrderStatus


class InMemoryOrderRepository(OrderRepositoryPort):
    """Dictionary-backed order repository with an auto-incrementing id."""

    def __init__(self) -> None:
        self._store: dict[int, Order] = {}
        self._sequence = 0

    def add(self, order: Order) -> Order:
        self._sequence += 1
        stored = replace(order, id=self._sequence)
        self._store[self._sequence] = stored
        return stored

    def get(self, order_id: int) -> Order:
        try:
            return self._store[order_id]
        except KeyError as exc:
            raise OrderNotFound(order_id) from exc

    def update(self, order: Order) -> Order:
        if order.id is None or order.id not in self._store:
            raise OrderNotFound(order.id)
        self._store[order.id] = order
        return order

    def delete(self, order_id: int) -> None:
        if order_id not in self._store:
            raise OrderNotFound(order_id)
        del self._store[order_id]

    def list(
        self,
        *,
        table_number: Optional[int] = None,
        status: Optional[OrderStatus] = None,
    ) -> list[Order]:
        orders = list(self._store.values())
        if table_number is not None:
            orders = [o for o in orders if o.table_number == table_number]
        if status is not None:
            orders = [o for o in orders if o.status == status]
        return sorted(orders, key=lambda o: o.id or 0)
