"""Direct contract tests for the in-memory outbound adapter."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from orders.adapters.outbound.memory_repository import InMemoryOrderRepository
from orders.domain.entities import Order, OrderItem
from orders.domain.exceptions import OrderNotFound
from orders.domain.value_objects import OrderStatus


@pytest.fixture
def repo() -> InMemoryOrderRepository:
    return InMemoryOrderRepository()


def _order(table: int = 1) -> Order:
    return Order(table_number=table, items=(OrderItem("Чай", Decimal("100")),))


class TestAddAndGet:
    def test_add_assigns_incrementing_ids(self, repo):
        first = repo.add(_order())
        second = repo.add(_order())
        assert (first.id, second.id) == (1, 2)

    def test_get_missing_raises(self, repo):
        with pytest.raises(OrderNotFound):
            repo.get(123)


class TestUpdate:
    def test_update_persists_changes(self, repo):
        order = repo.add(_order())
        updated = repo.update(order.change_status(OrderStatus.READY))
        assert repo.get(order.id).status is OrderStatus.READY
        assert updated.status is OrderStatus.READY

    def test_update_unpersisted_order_raises(self, repo):
        with pytest.raises(OrderNotFound):
            repo.update(_order())  # id is None

    def test_update_unknown_id_raises(self, repo):
        ghost = replace(_order(), id=999)
        with pytest.raises(OrderNotFound):
            repo.update(ghost)


class TestDelete:
    def test_delete_removes(self, repo):
        order = repo.add(_order())
        repo.delete(order.id)
        assert repo.list() == []

    def test_delete_missing_raises(self, repo):
        with pytest.raises(OrderNotFound):
            repo.delete(42)


class TestList:
    def test_filters_by_table_and_status(self, repo):
        repo.add(_order(table=1))
        o2 = repo.add(_order(table=2))
        repo.update(o2.change_status(OrderStatus.PAID))

        assert len(repo.list(table_number=1)) == 1
        assert len(repo.list(status=OrderStatus.PAID)) == 1
        assert repo.list(table_number=2, status=OrderStatus.PENDING) == []

    def test_results_sorted_by_id(self, repo):
        for _ in range(3):
            repo.add(_order())
        ids = [o.id for o in repo.list()]
        assert ids == sorted(ids)
