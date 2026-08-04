"""Django model discovery entrypoint.

In this hexagonal layout the persistence models are defined in the outbound
adapter (``orders.adapters.outbound.orm``) to keep the domain layer free of
framework dependencies. Django, however, discovers models via ``<app>/models``,
so we re-export them here. The domain entities in ``orders.domain`` never
import anything from this module.

The concrete ORM models are added in Phase 4; until then this module is an
intentional placeholder so the app boots cleanly.
"""

from __future__ import annotations

# Phase 4 will add:
# from orders.adapters.outbound.orm import OrderItemModel, OrderModel
#
# __all__ = ["OrderModel", "OrderItemModel"]
