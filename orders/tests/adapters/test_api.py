"""Tests for the REST API inbound adapter via DRF's APIClient (real DB)."""

from __future__ import annotations

from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from orders.adapters.outbound.django_repository import DjangoOrderRepository
from orders.domain.entities import Order, OrderItem
from orders.domain.value_objects import OrderStatus

pytestmark = pytest.mark.django_db


@pytest.fixture
def api() -> APIClient:
    return APIClient()


@pytest.fixture
def repo() -> DjangoOrderRepository:
    return DjangoOrderRepository()


@pytest.fixture
def order(repo) -> Order:
    return repo.add(
        Order(table_number=4, items=(OrderItem("Капучино", Decimal("180")),))
    )


class TestCreate:
    def test_creates_order(self, api, repo):
        payload = {
            "table_number": 7,
            "items": [
                {"name": "Латте", "price": "200.00"},
                {"name": "Маффин", "price": "150.00"},
            ],
        }
        response = api.post("/api/orders/", payload, format="json")
        assert response.status_code == 201
        assert response.data["total_price"] == "350.00"
        assert response.data["status"] == "pending"
        assert len(repo.list()) == 1

    def test_rejects_empty_items(self, api):
        response = api.post(
            "/api/orders/", {"table_number": 1, "items": []}, format="json"
        )
        assert response.status_code == 400

    def test_rejects_invalid_table(self, api):
        payload = {"table_number": 0, "items": [{"name": "X", "price": "1"}]}
        response = api.post("/api/orders/", payload, format="json")
        assert response.status_code == 400


class TestListAndRetrieve:
    def test_list_returns_orders(self, api, order):
        response = api.get("/api/orders/")
        assert response.status_code == 200
        assert len(response.data) == 1

    def test_filter_by_status(self, api, repo, order):
        response = api.get("/api/orders/", {"status": "paid"})
        assert list(response.data) == []

    def test_filter_by_table_number(self, api, repo):
        repo.add(Order(table_number=1, items=(OrderItem("A", Decimal("10")),)))
        repo.add(Order(table_number=2, items=(OrderItem("B", Decimal("20")),)))
        response = api.get("/api/orders/", {"table_number": 1})
        assert len(response.data) == 1
        assert response.data[0]["table_number"] == 1

    def test_retrieve(self, api, order):
        response = api.get(f"/api/orders/{order.id}/")
        assert response.status_code == 200
        assert response.data["id"] == order.id
        assert response.data["items"][0]["name"] == "Капучино"

    def test_retrieve_missing_returns_404(self, api):
        response = api.get("/api/orders/999/")
        assert response.status_code == 404


class TestEditItems:
    def test_patch_replaces_items(self, api, repo, order):
        payload = {"items": [{"name": "Эспрессо", "price": "140"}]}
        response = api.patch(f"/api/orders/{order.id}/", payload, format="json")
        assert response.status_code == 200
        assert response.data["total_price"] == "140.00"
        assert len(repo.get(order.id).items) == 1

    def test_patch_missing_returns_404(self, api):
        response = api.patch(
            "/api/orders/999/", {"items": [{"name": "X", "price": "1"}]}, format="json"
        )
        assert response.status_code == 404


class TestDelete:
    def test_delete(self, api, repo, order):
        response = api.delete(f"/api/orders/{order.id}/")
        assert response.status_code == 204
        assert repo.list() == []

    def test_delete_missing_returns_404(self, api):
        response = api.delete("/api/orders/999/")
        assert response.status_code == 404


class TestChangeStatus:
    def test_valid_transition(self, api, repo, order):
        response = api.post(
            f"/api/orders/{order.id}/status/", {"status": "ready"}, format="json"
        )
        assert response.status_code == 200
        assert response.data["status"] == "ready"
        assert repo.get(order.id).status is OrderStatus.READY

    def test_invalid_transition_returns_400(self, api, repo, order):
        repo.update(order.change_status(OrderStatus.PAID))
        response = api.post(
            f"/api/orders/{order.id}/status/", {"status": "pending"}, format="json"
        )
        assert response.status_code == 400
        assert repo.get(order.id).status is OrderStatus.PAID

    def test_unknown_status_returns_400(self, api, order):
        response = api.post(
            f"/api/orders/{order.id}/status/", {"status": "cooking"}, format="json"
        )
        assert response.status_code == 400


class TestRevenue:
    def test_revenue_sums_paid(self, api, repo):
        o = repo.add(Order(table_number=1, items=(OrderItem("A", Decimal("300")),)))
        repo.update(o.change_status(OrderStatus.PAID))
        response = api.get("/api/orders/revenue/")
        assert response.status_code == 200
        assert response.data["total"] == "300.00"
        assert response.data["orders_count"] == 1
