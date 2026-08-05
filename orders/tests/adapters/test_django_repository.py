"""Integration tests for the Django ORM repository (real test database)."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from orders.adapters.outbound.django_repository import DjangoOrderRepository
from orders.adapters.outbound.orm import OrderItemModel, OrderModel
from orders.domain.entities import Order, OrderItem
from orders.domain.exceptions import OrderNotFound
from orders.domain.value_objects import OrderStatus

pytestmark = pytest.mark.django_db


@pytest.fixture
def repo() -> DjangoOrderRepository:
    return DjangoOrderRepository()


def _order(table: int = 3, prices=("180", "120.50")) -> Order:
    items = tuple(OrderItem(f"Блюдо {i}", Decimal(p)) for i, p in enumerate(prices))
    return Order(table_number=table, items=items)


class TestAdd:
    def test_persists_order_and_items(self, repo):
        saved = repo.add(_order())
        assert saved.id is not None
        assert saved.created_at is not None
        assert len(saved.items) == 2
        assert OrderModel.objects.count() == 1
        assert OrderItemModel.objects.count() == 2

    def test_stores_total_price_column(self, repo):
        saved = repo.add(_order(prices=("180", "120.50")))
        stored = OrderModel.objects.get(pk=saved.id)
        assert stored.total_price == Decimal("300.50")
        assert saved.total_price == Decimal("300.50")

    def test_default_status_is_pending(self, repo):
        saved = repo.add(_order())
        assert saved.status is OrderStatus.PENDING


class TestGet:
    def test_roundtrips_domain_entity(self, repo):
        saved = repo.add(_order(table=9))
        loaded = repo.get(saved.id)
        assert loaded.table_number == 9
        assert loaded.status is OrderStatus.PENDING
        assert [i.name for i in loaded.items] == ["Блюдо 0", "Блюдо 1"]

    def test_missing_raises(self, repo):
        with pytest.raises(OrderNotFound):
            repo.get(999)


class TestUpdate:
    def test_status_change_persists(self, repo):
        saved = repo.add(_order())
        updated = repo.update(saved.change_status(OrderStatus.READY))
        assert updated.status is OrderStatus.READY
        assert OrderModel.objects.get(pk=saved.id).status == "ready"

    def test_replacing_items_recomputes_total_and_removes_old_rows(self, repo):
        saved = repo.add(_order(prices=("100", "100")))
        new = replace(
            saved,
            items=(OrderItem("Латте", Decimal("200")),),
        )
        updated = repo.update(new)
        assert updated.total_price == Decimal("200")
        assert len(updated.items) == 1
        # old item rows gone, no orphans
        assert OrderItemModel.objects.filter(order_id=saved.id).count() == 1
        assert OrderItemModel.objects.count() == 1

    def test_unpersisted_order_raises(self, repo):
        with pytest.raises(OrderNotFound):
            repo.update(_order())  # id is None

    def test_unknown_id_raises(self, repo):
        with pytest.raises(OrderNotFound):
            repo.update(replace(_order(), id=12345))


class TestDelete:
    def test_removes_order_and_cascades_items(self, repo):
        saved = repo.add(_order())
        repo.delete(saved.id)
        assert OrderModel.objects.count() == 0
        assert OrderItemModel.objects.count() == 0

    def test_missing_raises(self, repo):
        with pytest.raises(OrderNotFound):
            repo.delete(404)


class TestList:
    @pytest.fixture
    def seeded(self, repo):
        repo.add(_order(table=1))
        second = repo.add(_order(table=2))
        repo.update(second.change_status(OrderStatus.PAID))
        return repo

    def test_returns_all_ordered_by_id(self, seeded):
        orders = seeded.list()
        assert [o.id for o in orders] == sorted(o.id for o in orders)
        assert len(orders) == 2

    def test_filter_by_table_number(self, seeded):
        assert len(seeded.list(table_number=1)) == 1

    def test_filter_by_status(self, seeded):
        paid = seeded.list(status=OrderStatus.PAID)
        assert len(paid) == 1
        assert paid[0].status is OrderStatus.PAID

    def test_combined_filter_empty(self, seeded):
        assert seeded.list(table_number=1, status=OrderStatus.PAID) == []


class TestModelStr:
    def test_order_and_item_str(self, repo):
        saved = repo.add(_order(table=5))
        order_model = OrderModel.objects.get(pk=saved.id)
        item_model = order_model.items.first()
        assert str(saved.id) in str(order_model)
        assert "стол 5" in str(order_model)
        assert "Блюдо 0" in str(item_model)
