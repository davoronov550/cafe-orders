"""Use case: calculate total revenue for paid orders (shift revenue)."""

from __future__ import annotations

from decimal import Decimal

from orders.application.dto import RevenueReport
from orders.application.ports.repositories import OrderRepositoryPort
from orders.domain.value_objects import OrderStatus


class CalculateShiftRevenue:
    """Sum the totals of all orders in the ``PAID`` status."""

    def __init__(self, repository: OrderRepositoryPort) -> None:
        self._repository = repository

    def execute(self) -> RevenueReport:
        paid_orders = self._repository.list(status=OrderStatus.PAID)
        total = sum((order.total_price for order in paid_orders), Decimal("0"))
        return RevenueReport(total=total, orders_count=len(paid_orders))
