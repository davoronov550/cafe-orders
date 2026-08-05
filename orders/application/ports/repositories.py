"""Outbound port: the persistence contract the application depends on.

The application layer talks only to this abstraction. Concrete adapters
(Django ORM, in-memory) implement it. It models a *capability* (store and
query orders), not a technology.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from orders.domain.entities import Order
from orders.domain.value_objects import OrderStatus


class OrderRepositoryPort(ABC):
    """Repository capability for orders."""

    @abstractmethod
    def add(self, order: Order) -> Order:
        """Persist a new order and return it with its assigned id."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: int) -> Order:
        """Return the order with ``order_id`` or raise ``OrderNotFound``."""
        raise NotImplementedError

    @abstractmethod
    def update(self, order: Order) -> Order:
        """Persist changes to an existing order; raise ``OrderNotFound`` if absent."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, order_id: int) -> None:
        """Remove an order; raise ``OrderNotFound`` if it does not exist."""
        raise NotImplementedError

    @abstractmethod
    def list(
        self,
        *,
        table_number: Optional[int] = None,
        status: Optional[OrderStatus] = None,
    ) -> list[Order]:
        """Return orders matching the given structured filters (all if none)."""
        raise NotImplementedError
