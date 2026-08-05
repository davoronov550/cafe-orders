"""Data transfer objects for use-case inputs and outputs.

DTOs decouple transport (HTTP forms, JSON, CLI) from the domain. Inbound
adapters build these plain structures; use cases consume them and return domain
entities (or small report DTOs) — never framework or ORM objects.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Sequence


@dataclass(frozen=True)
class OrderItemInput:
    """One dish line as received from the transport layer."""

    name: str
    price: object  # str / int / float / Decimal — coerced by the domain


@dataclass(frozen=True)
class CreateOrderInput:
    """Input for creating a new order."""

    table_number: int
    items: Sequence[OrderItemInput] = field(default_factory=tuple)


@dataclass(frozen=True)
class EditItemsInput:
    """Input for replacing the item list of an existing order."""

    order_id: int
    items: Sequence[OrderItemInput] = field(default_factory=tuple)


@dataclass(frozen=True)
class RevenueReport:
    """Result of the shift-revenue calculation."""

    total: Decimal
    orders_count: int
