"""Shared fixtures for application-layer (use-case) tests."""

from __future__ import annotations

from decimal import Decimal

import pytest

from orders.adapters.outbound.memory_repository import InMemoryOrderRepository
from orders.application.dto import CreateOrderInput, OrderItemInput
from orders.application.use_cases.create_order import CreateOrder


@pytest.fixture
def repo() -> InMemoryOrderRepository:
    """A fresh in-memory repository per test."""
    return InMemoryOrderRepository()


@pytest.fixture
def make_order(repo):
    """Factory: persist an order with the given items and return it."""

    def _make(table_number: int = 1, items=None):
        items = items or [OrderItemInput("Капучино", Decimal("180"))]
        return CreateOrder(repo).execute(
            CreateOrderInput(table_number=table_number, items=items)
        )

    return _make
