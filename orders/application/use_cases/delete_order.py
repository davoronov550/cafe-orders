"""Use case: delete an order by id."""

from __future__ import annotations

from orders.application.ports.repositories import OrderRepositoryPort


class DeleteOrder:
    """Remove an order; raises ``OrderNotFound`` if it does not exist."""

    def __init__(self, repository: OrderRepositoryPort) -> None:
        self._repository = repository

    def execute(self, order_id: int) -> None:
        self._repository.delete(order_id)
