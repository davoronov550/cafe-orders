"""Tests for domain value objects (pure Python, no Django)."""

from __future__ import annotations

import pytest

from orders.domain.value_objects import OrderStatus


class TestOrderStatusLabels:
    def test_each_status_has_russian_label(self):
        assert OrderStatus.PENDING.label == "в ожидании"
        assert OrderStatus.READY.label == "готово"
        assert OrderStatus.PAID.label == "оплачено"

    def test_from_value_roundtrip(self):
        assert OrderStatus("pending") is OrderStatus.PENDING
        assert OrderStatus.PAID.value == "paid"

    def test_choices_returns_value_label_pairs(self):
        choices = OrderStatus.choices()
        assert ("pending", "в ожидании") in choices
        assert ("ready", "готово") in choices
        assert ("paid", "оплачено") in choices
        assert len(choices) == 3


class TestOrderStatusTransitions:
    @pytest.mark.parametrize(
        ("source", "target"),
        [
            (OrderStatus.PENDING, OrderStatus.READY),
            (OrderStatus.PENDING, OrderStatus.PAID),
            (OrderStatus.READY, OrderStatus.PAID),
        ],
    )
    def test_allowed_transitions(self, source, target):
        assert source.can_transition_to(target) is True

    @pytest.mark.parametrize(
        ("source", "target"),
        [
            (OrderStatus.PENDING, OrderStatus.PENDING),
            (OrderStatus.READY, OrderStatus.PENDING),
            (OrderStatus.READY, OrderStatus.READY),
            (OrderStatus.PAID, OrderStatus.PENDING),
            (OrderStatus.PAID, OrderStatus.READY),
            (OrderStatus.PAID, OrderStatus.PAID),
        ],
    )
    def test_forbidden_transitions(self, source, target):
        assert source.can_transition_to(target) is False

    def test_paid_is_terminal(self):
        assert OrderStatus.PAID.is_terminal is True
        assert OrderStatus.PENDING.is_terminal is False
