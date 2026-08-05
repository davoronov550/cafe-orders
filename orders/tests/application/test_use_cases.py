"""Use-case unit tests with an in-memory repository (no Django, no DB)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from orders.application.dto import (
    CreateOrderInput,
    EditItemsInput,
    OrderItemInput,
)
from orders.application.use_cases.change_status import ChangeStatus
from orders.application.use_cases.create_order import CreateOrder
from orders.application.use_cases.delete_order import DeleteOrder
from orders.application.use_cases.edit_items import EditOrderItems
from orders.application.use_cases.list_orders import ListOrders
from orders.application.use_cases.shift_revenue import CalculateShiftRevenue
from orders.domain.exceptions import (
    InvalidOrderData,
    InvalidStatusTransition,
    OrderNotFound,
)
from orders.domain.value_objects import OrderStatus


class TestCreateOrder:
    def test_creates_order_with_id_total_and_pending_status(self, repo):
        result = CreateOrder(repo).execute(
            CreateOrderInput(
                table_number=7,
                items=[
                    OrderItemInput("Капучино", Decimal("180")),
                    OrderItemInput("Круассан", "120.50"),
                ],
            )
        )
        assert result.id is not None
        assert result.table_number == 7
        assert result.total_price == Decimal("300.50")
        assert result.status is OrderStatus.PENDING

    def test_rejects_order_without_items(self, repo):
        with pytest.raises(InvalidOrderData):
            CreateOrder(repo).execute(CreateOrderInput(table_number=1, items=[]))

    def test_rejects_invalid_table(self, repo):
        with pytest.raises(InvalidOrderData):
            CreateOrder(repo).execute(
                CreateOrderInput(table_number=0, items=[OrderItemInput("X", "1")])
            )

    def test_ids_are_unique_and_incrementing(self, repo, make_order):
        first = make_order()
        second = make_order()
        assert second.id == first.id + 1


class TestDeleteOrder:
    def test_deletes_existing_order(self, repo, make_order):
        order = make_order()
        DeleteOrder(repo).execute(order.id)
        with pytest.raises(OrderNotFound):
            repo.get(order.id)

    def test_deleting_missing_order_raises(self, repo):
        with pytest.raises(OrderNotFound):
            DeleteOrder(repo).execute(999)


class TestChangeStatus:
    def test_valid_change_persists(self, repo, make_order):
        order = make_order()
        updated = ChangeStatus(repo).execute(order.id, OrderStatus.READY)
        assert updated.status is OrderStatus.READY
        assert repo.get(order.id).status is OrderStatus.READY

    def test_accepts_status_as_string(self, repo, make_order):
        order = make_order()
        updated = ChangeStatus(repo).execute(order.id, "paid")
        assert updated.status is OrderStatus.PAID

    def test_invalid_transition_raises(self, repo, make_order):
        order = make_order()
        ChangeStatus(repo).execute(order.id, OrderStatus.PAID)
        with pytest.raises(InvalidStatusTransition):
            ChangeStatus(repo).execute(order.id, OrderStatus.PENDING)

    def test_unknown_status_raises(self, repo, make_order):
        order = make_order()
        with pytest.raises(InvalidOrderData):
            ChangeStatus(repo).execute(order.id, "cooking")

    def test_missing_order_raises(self, repo):
        with pytest.raises(OrderNotFound):
            ChangeStatus(repo).execute(999, OrderStatus.READY)


class TestEditOrderItems:
    def test_replaces_items_and_recalculates_total(self, repo, make_order):
        order = make_order()
        updated = EditOrderItems(repo).execute(
            EditItemsInput(
                order_id=order.id,
                items=[
                    OrderItemInput("Латте", "200"),
                    OrderItemInput("Маффин", "150"),
                ],
            )
        )
        assert len(updated.items) == 2
        assert updated.total_price == Decimal("350")
        assert updated.id == order.id  # identity and status preserved

    def test_rejects_empty_item_list(self, repo, make_order):
        order = make_order()
        with pytest.raises(InvalidOrderData):
            EditOrderItems(repo).execute(EditItemsInput(order_id=order.id, items=[]))

    def test_missing_order_raises(self, repo):
        with pytest.raises(OrderNotFound):
            EditOrderItems(repo).execute(
                EditItemsInput(order_id=999, items=[OrderItemInput("X", "1")])
            )


class TestListOrders:
    @pytest.fixture
    def seeded(self, repo, make_order):
        make_order(table_number=1)          # id 1, pending
        o2 = make_order(table_number=2)     # id 2 -> ready
        ChangeStatus(repo).execute(o2.id, OrderStatus.READY)
        o3 = make_order(table_number=1)     # id 3 -> paid
        ChangeStatus(repo).execute(o3.id, OrderStatus.PAID)
        return repo

    def test_lists_all(self, seeded):
        assert len(ListOrders(seeded).execute()) == 3

    def test_search_by_table_number(self, seeded):
        result = ListOrders(seeded).execute(search="1")
        assert {o.table_number for o in result} == {1}
        assert len(result) == 2

    def test_search_by_status_value(self, seeded):
        result = ListOrders(seeded).execute(search="paid")
        assert len(result) == 1
        assert result[0].status is OrderStatus.PAID

    def test_search_by_partial_status_label(self, seeded):
        result = ListOrders(seeded).execute(search="ожид")
        assert all(o.status is OrderStatus.PENDING for o in result)
        assert len(result) == 1

    def test_status_filter(self, seeded):
        result = ListOrders(seeded).execute(status=OrderStatus.READY)
        assert len(result) == 1
        assert result[0].status is OrderStatus.READY

    def test_unrecognised_search_returns_empty(self, seeded):
        assert ListOrders(seeded).execute(search="zzz") == []

    def test_explicit_table_number_filter(self, seeded):
        result = ListOrders(seeded).execute(table_number=1)
        assert {o.table_number for o in result} == {1}
        assert len(result) == 2

    def test_explicit_table_and_status(self, seeded):
        result = ListOrders(seeded).execute(table_number=1, status=OrderStatus.PAID)
        assert len(result) == 1


class TestCalculateShiftRevenue:
    def test_sums_only_paid_orders(self, repo, make_order):
        make_order(items=[OrderItemInput("A", "100")])          # pending
        paid = make_order(items=[OrderItemInput("B", "250")])
        ChangeStatus(repo).execute(paid.id, OrderStatus.PAID)
        paid2 = make_order(items=[OrderItemInput("C", "300")])
        ChangeStatus(repo).execute(paid2.id, OrderStatus.PAID)

        report = CalculateShiftRevenue(repo).execute()
        assert report.total == Decimal("550")
        assert report.orders_count == 2

    def test_zero_when_no_paid_orders(self, repo, make_order):
        make_order()
        report = CalculateShiftRevenue(repo).execute()
        assert report.total == Decimal("0")
        assert report.orders_count == 0
