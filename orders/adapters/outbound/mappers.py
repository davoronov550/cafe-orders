"""Mapping between Django ORM models and domain entities.

Mapping lives in the adapter, never in use cases or the domain. Only
``to_domain`` is needed as a full converter; writing to the ORM is handled
field-by-field inside the repository (which also manages the child rows).
"""

from __future__ import annotations

from orders.domain.entities import Order, OrderItem
from orders.domain.value_objects import OrderStatus

from .orm import OrderModel


def to_domain(model: OrderModel) -> Order:
    """Rehydrate a domain ``Order`` from an ``OrderModel`` (with its items)."""
    items = tuple(
        OrderItem(name=item.name, price=item.price) for item in model.items.all()
    )
    return Order(
        id=model.pk,
        table_number=model.table_number,
        items=items,
        status=OrderStatus.from_value(model.status),
        created_at=model.created_at,
    )
