"""Use case: list orders with optional search and status filter."""

from __future__ import annotations

from typing import Optional

from orders.application.ports.repositories import OrderRepositoryPort
from orders.domain.entities import Order
from orders.domain.value_objects import OrderStatus


def _match_status(text: str) -> Optional[OrderStatus]:
    """Best-effort match of free text to a status (by value or label substring)."""
    needle = text.strip().lower()
    for status in OrderStatus:
        if needle == status.value or needle in status.label.lower():
            return status
    return None


class ListOrders:
    """Return orders, interpreting a free-text search box.

    ``search`` may be a table number (digits) or a status (value/label). A
    non-empty search that matches neither yields an empty list. ``status`` is an
    explicit filter (e.g. the status dropdown) and is always applied.
    """

    def __init__(self, repository: OrderRepositoryPort) -> None:
        self._repository = repository

    def execute(
        self,
        *,
        search: Optional[str] = None,
        status: Optional[OrderStatus] = None,
    ) -> list[Order]:
        table_number: Optional[int] = None

        if search and search.strip():
            term = search.strip()
            if term.isdigit():
                table_number = int(term)
            else:
                matched = _match_status(term)
                if matched is None:
                    return []  # search term matches nothing
                status = matched

        return self._repository.list(table_number=table_number, status=status)
