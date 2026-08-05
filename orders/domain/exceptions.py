"""Domain-level exceptions.

These are framework-agnostic: adapters (web/API) translate them into the
appropriate transport errors (HTTP 400/404, user messages, etc.).
"""

from __future__ import annotations


class DomainError(Exception):
    """Base class for all domain errors."""


class InvalidOrderData(DomainError):
    """Raised when order/item data violates a domain invariant."""


class InvalidStatusTransition(DomainError):
    """Raised when an order status change is not allowed."""


class OrderNotFound(DomainError):
    """Raised when an order cannot be located by its identifier."""

    def __init__(self, order_id: object) -> None:
        self.order_id = order_id
        super().__init__(f"Заказ с id={order_id} не найден")
