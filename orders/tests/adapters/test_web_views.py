"""Tests for the web inbound adapter via the Django test client (real DB)."""

from __future__ import annotations

from decimal import Decimal

import pytest
from django.urls import reverse

from orders.adapters.outbound.django_repository import DjangoOrderRepository
from orders.domain.entities import Order, OrderItem
from orders.domain.value_objects import OrderStatus

pytestmark = pytest.mark.django_db


@pytest.fixture
def repo() -> DjangoOrderRepository:
    return DjangoOrderRepository()


@pytest.fixture
def order(repo) -> Order:
    return repo.add(
        Order(table_number=4, items=(OrderItem("Капучино", Decimal("180")),))
    )


def _item_post(total=1, **rows):
    """Build formset POST data. rows like name0='X', price0='10'."""
    data = {
        "items-TOTAL_FORMS": str(total),
        "items-INITIAL_FORMS": "0",
        "items-MIN_NUM_FORMS": "1",
        "items-MAX_NUM_FORMS": "1000",
    }
    data.update(rows)
    return data


class TestOrderList:
    def test_empty_list_renders(self, client):
        response = client.get(reverse("orders_web:list"))
        assert response.status_code == 200
        assert "Заказы не найдены" in response.content.decode()

    def test_shows_existing_order(self, client, order):
        response = client.get(reverse("orders_web:list"))
        body = response.content.decode()
        assert f"#{order.id}" in body
        assert "Капучино" in body

    def test_search_by_table(self, client, repo):
        repo.add(Order(table_number=1, items=(OrderItem("Мохито", Decimal("10")),)))
        repo.add(Order(table_number=2, items=(OrderItem("Гляссе", Decimal("20")),)))
        response = client.get(reverse("orders_web:list"), {"q": "1"})
        body = response.content.decode()
        assert "Мохито" in body and "Гляссе" not in body

    def test_filter_by_status(self, client, repo, order):
        response = client.get(reverse("orders_web:list"), {"status": "paid"})
        assert "Заказы не найдены" in response.content.decode()

    def test_invalid_status_param_is_ignored(self, client, order):
        # A bogus status filter must not crash; it is simply ignored.
        response = client.get(reverse("orders_web:list"), {"status": "bogus"})
        assert response.status_code == 200
        assert f"#{order.id}" in response.content.decode()


class TestOrderCreate:
    def test_get_renders_form(self, client):
        response = client.get(reverse("orders_web:create"))
        assert response.status_code == 200
        assert "Номер стола" in response.content.decode()

    def test_post_creates_order(self, client, repo):
        data = {"table_number": "7"}
        data.update(_item_post(total=1, **{"items-0-name": "Латте", "items-0-price": "200"}))
        response = client.post(reverse("orders_web:create"), data)
        assert response.status_code == 302
        orders = repo.list()
        assert len(orders) == 1
        assert orders[0].total_price == Decimal("200")

    def test_post_without_items_rerenders_with_error(self, client, repo):
        data = {"table_number": "7"}
        data.update(_item_post(total=1))  # no dish rows filled
        response = client.post(reverse("orders_web:create"), data)
        assert response.status_code == 200  # re-rendered, not redirected
        assert repo.list() == []

    def test_post_invalid_table_rerenders(self, client, repo):
        data = {"table_number": "0"}
        data.update(_item_post(total=1, **{"items-0-name": "X", "items-0-price": "10"}))
        response = client.post(reverse("orders_web:create"), data)
        assert response.status_code == 200
        assert repo.list() == []


class TestOrderEdit:
    def test_get_prefills_items(self, client, order):
        response = client.get(reverse("orders_web:edit", args=[order.id]))
        assert response.status_code == 200
        assert "Капучино" in response.content.decode()

    def test_post_replaces_items(self, client, repo, order):
        data = {"table_number": str(order.table_number)}
        data.update(
            _item_post(
                total=2,
                **{
                    "items-0-name": "Эспрессо",
                    "items-0-price": "140",
                    "items-1-name": "Чизкейк",
                    "items-1-price": "260",
                },
            )
        )
        response = client.post(reverse("orders_web:edit", args=[order.id]), data)
        assert response.status_code == 302
        updated = repo.get(order.id)
        assert updated.total_price == Decimal("400")
        assert len(updated.items) == 2

    def test_edit_missing_order_redirects(self, client):
        response = client.get(reverse("orders_web:edit", args=[999]))
        assert response.status_code == 302


class TestOrderDelete:
    def test_get_shows_confirmation(self, client, order):
        response = client.get(reverse("orders_web:delete", args=[order.id]))
        assert response.status_code == 200
        assert "Удалить заказ" in response.content.decode()

    def test_post_deletes(self, client, repo, order):
        response = client.post(reverse("orders_web:delete", args=[order.id]))
        assert response.status_code == 302
        assert repo.list() == []

    def test_delete_missing_redirects(self, client):
        response = client.post(reverse("orders_web:delete", args=[999]))
        assert response.status_code == 302

    def test_confirm_page_missing_redirects(self, client):
        response = client.get(reverse("orders_web:delete", args=[999]))
        assert response.status_code == 302


class TestChangeStatus:
    def test_valid_transition(self, client, repo, order):
        response = client.post(
            reverse("orders_web:change_status", args=[order.id]), {"status": "ready"}
        )
        assert response.status_code == 302
        assert repo.get(order.id).status is OrderStatus.READY

    def test_invalid_transition_shows_message(self, client, repo, order):
        repo.update(order.change_status(OrderStatus.PAID))
        response = client.post(
            reverse("orders_web:change_status", args=[order.id]),
            {"status": "pending"},
            follow=True,
        )
        assert response.status_code == 200
        assert repo.get(order.id).status is OrderStatus.PAID  # unchanged
        # the rejection reason is surfaced as a flash message
        assert "Нельзя перейти" in response.content.decode()


class TestRevenue:
    def test_revenue_sums_paid(self, client, repo):
        o = repo.add(Order(table_number=1, items=(OrderItem("A", Decimal("300")),)))
        repo.update(o.change_status(OrderStatus.PAID))
        response = client.get(reverse("orders_web:revenue"))
        assert response.status_code == 200
        assert "300" in response.content.decode()
