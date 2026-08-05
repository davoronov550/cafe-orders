"""Domain value objects for the orders context (pure Python, no Django)."""

from __future__ import annotations

from enum import Enum

from .exceptions import InvalidOrderData


class OrderStatus(Enum):
    """Lifecycle status of an order.

    The stored value is a stable machine string; ``label`` provides the
    Russian display text. Allowed transitions encode the café workflow:
    a pending order can become ready or be paid directly, a ready order can
    be paid, and a paid order is terminal.
    """

    PENDING = "pending"
    READY = "ready"
    PAID = "paid"

    @property
    def label(self) -> str:
        """Human-readable Russian label."""
        return _LABELS[self]

    @property
    def is_terminal(self) -> bool:
        """True if no further status change is allowed from here."""
        return not _ALLOWED_TRANSITIONS[self]

    def can_transition_to(self, target: "OrderStatus") -> bool:
        """Whether moving from this status to ``target`` is permitted."""
        return target in _ALLOWED_TRANSITIONS[self]

    @classmethod
    def choices(cls) -> list[tuple[str, str]]:
        """(value, label) pairs, suitable for forms/serializers/ORM choices."""
        return [(status.value, status.label) for status in cls]

    @classmethod
    def from_value(cls, value: "OrderStatus | str") -> "OrderStatus":
        """Coerce a stored value (or existing status) into an ``OrderStatus``.

        Raises ``InvalidOrderData`` for anything unrecognised, so the
        application boundary can surface a clean validation error.
        """
        if isinstance(value, cls):
            return value
        try:
            return cls(value)
        except ValueError as exc:
            raise InvalidOrderData(f"Неизвестный статус: {value!r}") from exc


_LABELS: dict[OrderStatus, str] = {
    OrderStatus.PENDING: "в ожидании",
    OrderStatus.READY: "готово",
    OrderStatus.PAID: "оплачено",
}

_ALLOWED_TRANSITIONS: dict[OrderStatus, frozenset[OrderStatus]] = {
    OrderStatus.PENDING: frozenset({OrderStatus.READY, OrderStatus.PAID}),
    OrderStatus.READY: frozenset({OrderStatus.PAID}),
    OrderStatus.PAID: frozenset(),
}
