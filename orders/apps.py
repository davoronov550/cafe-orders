from django.apps import AppConfig


class OrdersConfig(AppConfig):
    """App config for the orders bounded context.

    The Django ORM models live in ``orders.adapters.outbound.orm`` (the
    persistence adapter) rather than in a top-level ``models.py``. They are
    re-exported by ``orders/models.py`` so Django's app loader and the
    migrations framework discover them normally.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "orders"
    verbose_name = "Управление заказами"
