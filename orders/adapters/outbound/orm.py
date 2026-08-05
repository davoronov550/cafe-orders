"""Django ORM models — the persistence detail of the outbound adapter.

These are deliberately *not* the domain model: they carry no business rules,
only storage concerns. They are mapped to/from ``orders.domain`` entities by
``mappers.py``. Because they live outside ``orders/models.py``, each declares
``app_label = "orders"`` and is re-exported from ``orders/models.py`` so Django
discovers them for migrations and the admin.
"""

from __future__ import annotations

from django.db import models

from orders.domain.value_objects import OrderStatus


class OrderModel(models.Model):
    """Stored representation of an order."""

    table_number = models.PositiveIntegerField("Номер стола")
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=OrderStatus.choices(),
        default=OrderStatus.PENDING.value,
    )
    total_price = models.DecimalField(
        "Сумма", max_digits=10, decimal_places=2, default=0
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        app_label = "orders"
        db_table = "orders"
        ordering = ["id"]
        verbose_name = "заказ"
        verbose_name_plural = "заказы"
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["table_number"]),
        ]

    def __str__(self) -> str:
        return f"Заказ #{self.pk} (стол {self.table_number})"


class OrderItemModel(models.Model):
    """Stored representation of a single ordered dish."""

    order = models.ForeignKey(
        OrderModel,
        related_name="items",
        on_delete=models.CASCADE,
        verbose_name="Заказ",
    )
    name = models.CharField("Блюдо", max_length=200)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)

    class Meta:
        app_label = "orders"
        db_table = "order_items"
        ordering = ["id"]
        verbose_name = "позиция заказа"
        verbose_name_plural = "позиции заказа"

    def __str__(self) -> str:
        return f"{self.name} — {self.price}"
