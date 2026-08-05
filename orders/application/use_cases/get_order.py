"""Use case: fetch a single order by id."""

from __future__ import annotations

from orders.application.ports.repositories import OrderRepositoryPort
from orders.domain.entities import Order


class GetOrder:
    """Return one order; raises ``OrderNotFound`` if it does not exist."""

    def __init__(self, repository: OrderRepositoryPort) -> None:
        self._repository = repository

    def execute(self, order_id: int) -> Order:
        return self._repository.get(order_id)
