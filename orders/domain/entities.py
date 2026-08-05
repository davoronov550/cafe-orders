"""Domain entities for the orders context (pure Python, no Django).

Entities are immutable (frozen dataclasses). State-changing operations return
a new instance instead of mutating in place, which keeps business logic free of
hidden side effects and easy to test.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Optional

from .exceptions import InvalidOrderData, InvalidStatusTransition
from .value_objects import OrderStatus


def _to_decimal(value: object) -> Decimal:
    """Coerce a price-like value to Decimal, rejecting anything unparseable."""
    if isinstance(value, Decimal):
        return value
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise InvalidOrderData(f"Некорректная цена: {value!r}") from exc


@dataclass(frozen=True)
class OrderItem:
    """A single ordered dish with its price."""

    name: str
    price: Decimal

    def __post_init__(self) -> None:
        name = (self.name or "").strip()
        if not name:
            raise InvalidOrderData("Название блюда не может быть пустым")
        object.__setattr__(self, "name", name)

        price = _to_decimal(self.price)
        if price < 0:
            raise InvalidOrderData("Цена блюда не может быть отрицательной")
        object.__setattr__(self, "price", price)


@dataclass(frozen=True)
class Order:
    """An order placed at a table.

    ``id`` and ``created_at`` are ``None`` until the order has been persisted;
    they are populated by the persistence adapter on rehydration.
    """

    table_number: int
    items: tuple[OrderItem, ...] = ()
    status: OrderStatus = OrderStatus.PENDING
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        # bool is a subclass of int — reject it explicitly.
        if isinstance(self.table_number, bool) or not isinstance(self.table_number, int):
            raise InvalidOrderData("Номер стола должен быть целым числом")
        if self.table_number < 1:
            raise InvalidOrderData("Номер стола должен быть положительным числом")
        object.__setattr__(self, "items", tuple(self.items))

    @property
    def total_price(self) -> Decimal:
        """Sum of all item prices (Decimal, ``0`` for an empty order)."""
        return sum((item.price for item in self.items), Decimal("0"))

    def add_item(self, item: OrderItem) -> "Order":
        """Return a new order with ``item`` appended."""
        return replace(self, items=self.items + (item,))

    def with_item(self, name: str, price: object) -> "Order":
        """Convenience: build an ``OrderItem`` and append it."""
        return self.add_item(OrderItem(name=name, price=_to_decimal(price)))

    def remove_item(self, index: int) -> "Order":
        """Return a new order with the item at ``index`` removed."""
        if not isinstance(index, int) or index < 0 or index >= len(self.items):
            raise InvalidOrderData(f"Нет блюда с индексом {index}")
        new_items = self.items[:index] + self.items[index + 1 :]
        return replace(self, items=new_items)

    def change_status(self, new_status: OrderStatus) -> "Order":
        """Return a new order in ``new_status`` if the transition is allowed."""
        if not isinstance(new_status, OrderStatus):
            raise InvalidStatusTransition(f"Неизвестный статус: {new_status!r}")
        if not self.status.can_transition_to(new_status):
            raise InvalidStatusTransition(
                f"Нельзя перейти из «{self.status.label}» в «{new_status.label}»"
            )
        return replace(self, status=new_status)
