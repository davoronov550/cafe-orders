"""Tests for the composition root factories (with an injected repository)."""

from __future__ import annotations

from orders.adapters.outbound.memory_repository import InMemoryOrderRepository
from orders.composition import (
    make_change_status,
    make_create_order,
    make_delete_order,
    make_edit_items,
    make_list_orders,
    make_shift_revenue,
)
from orders.application.use_cases.change_status import ChangeStatus
from orders.application.use_cases.create_order import CreateOrder
from orders.application.use_cases.delete_order import DeleteOrder
from orders.application.use_cases.edit_items import EditOrderItems
from orders.application.use_cases.list_orders import ListOrders
from orders.application.use_cases.shift_revenue import CalculateShiftRevenue


def test_factories_build_expected_use_cases_with_injected_repo():
    repo = InMemoryOrderRepository()
    assert isinstance(make_create_order(repo), CreateOrder)
    assert isinstance(make_delete_order(repo), DeleteOrder)
    assert isinstance(make_change_status(repo), ChangeStatus)
    assert isinstance(make_edit_items(repo), EditOrderItems)
    assert isinstance(make_list_orders(repo), ListOrders)
    assert isinstance(make_shift_revenue(repo), CalculateShiftRevenue)
