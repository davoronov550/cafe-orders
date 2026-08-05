"""Tests for domain entities: OrderItem and Order (pure Python, no Django)."""

from __future__ import annotations

import dataclasses
from decimal import Decimal

import pytest

from orders.domain.entities import Order, OrderItem
from orders.domain.exceptions import InvalidOrderData, InvalidStatusTransition
from orders.domain.value_objects import OrderStatus


class TestOrderItem:
    def test_valid_item(self):
        item = OrderItem(name="Капучино", price=Decimal("180.00"))
        assert item.name == "Капучино"
        assert item.price == Decimal("180.00")

    def test_price_is_coerced_to_decimal(self):
        assert OrderItem(name="Чай", price=120).price == Decimal("120")
        assert OrderItem(name="Чай", price="99.50").price == Decimal("99.50")

    def test_name_is_stripped(self):
        assert OrderItem(name="  Латте  ", price=Decimal("200")).name == "Латте"

    @pytest.mark.parametrize("bad_name", ["", "   "])
    def test_empty_name_rejected(self, bad_name):
        with pytest.raises(InvalidOrderData):
            OrderItem(name=bad_name, price=Decimal("10"))

    def test_negative_price_rejected(self):
        with pytest.raises(InvalidOrderData):
            OrderItem(name="Кола", price=Decimal("-1"))

    def test_unparseable_price_rejected(self):
        with pytest.raises(InvalidOrderData):
            OrderItem(name="Кола", price="abc")

    def test_is_immutable(self):
        item = OrderItem(name="Кола", price=Decimal("150"))
        with pytest.raises(dataclasses.FrozenInstanceError):
            item.price = Decimal("0")  # type: ignore[misc]


class TestOrderCreation:
    def test_defaults(self):
        order = Order(table_number=5)
        assert order.table_number == 5
        assert order.items == ()
        assert order.status is OrderStatus.PENDING
        assert order.id is None

    @pytest.mark.parametrize("bad_table", [0, -3])
    def test_non_positive_table_rejected(self, bad_table):
        with pytest.raises(InvalidOrderData):
            Order(table_number=bad_table)

    def test_boolean_table_rejected(self):
        with pytest.raises(InvalidOrderData):
            Order(table_number=True)  # bool is not a valid table number

    def test_items_normalised_to_tuple(self):
        order = Order(table_number=1, items=[OrderItem("Чай", Decimal("100"))])
        assert isinstance(order.items, tuple)


class TestOrderTotalPrice:
    def test_empty_order_total_is_zero(self):
        assert Order(table_number=1).total_price == Decimal("0")

    def test_total_is_sum_of_item_prices(self):
        order = Order(
            table_number=1,
            items=(
                OrderItem("Капучино", Decimal("180.00")),
                OrderItem("Круассан", Decimal("120.50")),
            ),
        )
        assert order.total_price == Decimal("300.50")


class TestOrderItemMutations:
    def test_add_item_returns_new_order_and_leaves_original_untouched(self):
        original = Order(table_number=2)
        updated = original.add_item(OrderItem("Эспрессо", Decimal("140")))

        assert len(original.items) == 0  # immutability preserved
        assert len(updated.items) == 1
        assert updated.total_price == Decimal("140")

    def test_with_item_convenience(self):
        order = Order(table_number=2).with_item("Эспрессо", Decimal("140"))
        assert order.items[0].name == "Эспрессо"

    def test_remove_item_by_index(self):
        order = Order(
            table_number=2,
            items=(OrderItem("A", Decimal("10")), OrderItem("B", Decimal("20"))),
        )
        updated = order.remove_item(0)
        assert len(updated.items) == 1
        assert updated.items[0].name == "B"
        assert len(order.items) == 2  # original untouched

    @pytest.mark.parametrize("bad_index", [-1, 2, 99])
    def test_remove_item_invalid_index_rejected(self, bad_index):
        order = Order(table_number=2, items=(OrderItem("A", Decimal("10")),))
        with pytest.raises(InvalidOrderData):
            order.remove_item(bad_index)


class TestOrderStatusChange:
    def test_valid_transition_returns_new_order(self):
        order = Order(table_number=1)
        updated = order.change_status(OrderStatus.READY)
        assert updated.status is OrderStatus.READY
        assert order.status is OrderStatus.PENDING  # original untouched

    def test_pending_to_paid_allowed(self):
        assert Order(table_number=1).change_status(OrderStatus.PAID).status is OrderStatus.PAID

    def test_invalid_transition_rejected(self):
        paid = Order(table_number=1, status=OrderStatus.PAID)
        with pytest.raises(InvalidStatusTransition):
            paid.change_status(OrderStatus.PENDING)

    def test_same_status_rejected(self):
        with pytest.raises(InvalidStatusTransition):
            Order(table_number=1).change_status(OrderStatus.PENDING)

    def test_non_status_value_rejected(self):
        with pytest.raises(InvalidStatusTransition):
            Order(table_number=1).change_status("paid")  # type: ignore[arg-type]
