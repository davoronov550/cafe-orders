"""DRF exception handler that maps domain errors to HTTP responses.

Keeps the views free of try/except boilerplate: they call use cases and let
domain exceptions propagate. Infrastructure/transport errors are handled by
DRF's default handler first.
"""

from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from orders.domain.exceptions import DomainError, OrderNotFound


def domain_exception_handler(exc, context):
    """Translate ``DomainError`` subclasses into 404/400 JSON responses."""
    response = drf_exception_handler(exc, context)
    if response is not None:
        return response

    if isinstance(exc, OrderNotFound):
        return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
    if isinstance(exc, DomainError):
        return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    return None
