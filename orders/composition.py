"""Composition root: wire concrete adapters into use cases.

Inbound adapters (web views, API) call the ``make_*`` factories instead of
constructing use cases and repositories themselves. This keeps dependency
wiring in one auditable place and out of the domain/application layers.

The default repository is the Django ORM adapter, imported lazily so that pure
use-case tests (which inject their own in-memory repository) never trigger a
Django import.
"""

from __future__ import annotations

from orders.application.ports.repositories import OrderRepositoryPort
from orders.application.use_cases.change_status import ChangeStatus
from orders.application.use_cases.create_order import CreateOrder
from orders.application.use_cases.delete_order import DeleteOrder
from orders.application.use_cases.edit_items import EditOrderItems
from orders.application.use_cases.get_order import GetOrder
from orders.application.use_cases.list_orders import ListOrders
from orders.application.use_cases.shift_revenue import CalculateShiftRevenue


def default_repository() -> OrderRepositoryPort:
    """Return the production repository (Django ORM adapter, added in Phase 4)."""
    from orders.adapters.outbound.django_repository import DjangoOrderRepository

    return DjangoOrderRepository()


def _repo(repository: OrderRepositoryPort | None) -> OrderRepositoryPort:
    return repository if repository is not None else default_repository()


def make_create_order(repository: OrderRepositoryPort | None = None) -> CreateOrder:
    return CreateOrder(_repo(repository))


def make_delete_order(repository: OrderRepositoryPort | None = None) -> DeleteOrder:
    return DeleteOrder(_repo(repository))


def make_get_order(repository: OrderRepositoryPort | None = None) -> GetOrder:
    return GetOrder(_repo(repository))


def make_change_status(repository: OrderRepositoryPort | None = None) -> ChangeStatus:
    return ChangeStatus(_repo(repository))


def make_edit_items(repository: OrderRepositoryPort | None = None) -> EditOrderItems:
    return EditOrderItems(_repo(repository))


def make_list_orders(repository: OrderRepositoryPort | None = None) -> ListOrders:
    return ListOrders(_repo(repository))


def make_shift_revenue(
    repository: OrderRepositoryPort | None = None,
) -> CalculateShiftRevenue:
    return CalculateShiftRevenue(_repo(repository))
