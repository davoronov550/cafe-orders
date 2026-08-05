"""Web (HTML) inbound adapter.

Views translate HTTP requests into use-case calls (via the composition root)
and use-case results/domain errors into rendered pages and flash messages. They
hold no business logic.
"""

from __future__ import annotations

from typing import Optional

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from orders import composition
from orders.application.dto import CreateOrderInput, EditItemsInput, OrderItemInput
from orders.domain.exceptions import DomainError, OrderNotFound
from orders.domain.value_objects import OrderStatus

from .forms import OrderForm, OrderItemFormSet


def _items_from_formset(formset) -> list[OrderItemInput]:
    """Collect non-deleted, non-empty rows into item DTOs."""
    items: list[OrderItemInput] = []
    for form in formset:
        data = form.cleaned_data
        if not data or data.get("DELETE"):
            continue
        items.append(OrderItemInput(name=data["name"], price=data["price"]))
    return items


def order_list(request: HttpRequest) -> HttpResponse:
    """List orders with an optional search box and status filter."""
    search = request.GET.get("q", "").strip()
    status_value = request.GET.get("status", "").strip()

    status_filter: Optional[OrderStatus] = None
    if status_value:
        try:
            status_filter = OrderStatus.from_value(status_value)
        except DomainError:
            status_filter = None

    orders = composition.make_list_orders().execute(
        search=search or None, status=status_filter
    )

    context = {
        "orders": orders,
        "search": search,
        "status_choices": OrderStatus.choices(),
        "active_status": status_value,
    }
    return render(request, "orders/list.html", context)


def order_create(request: HttpRequest) -> HttpResponse:
    """Create a new order from a table number and a list of dishes."""
    if request.method == "POST":
        form = OrderForm(request.POST)
        formset = OrderItemFormSet(request.POST, prefix="items")
        if form.is_valid() and formset.is_valid():
            try:
                order = composition.make_create_order().execute(
                    CreateOrderInput(
                        table_number=form.cleaned_data["table_number"],
                        items=_items_from_formset(formset),
                    )
                )
            except DomainError as exc:
                messages.error(request, str(exc))
            else:
                messages.success(request, f"Заказ #{order.id} создан.")
                return redirect("orders_web:list")
    else:
        form = OrderForm()
        formset = OrderItemFormSet(prefix="items")

    context = {"form": form, "formset": formset, "mode": "create"}
    return render(request, "orders/form.html", context)


def order_edit(request: HttpRequest, order_id: int) -> HttpResponse:
    """Edit an order's dishes (add/remove); the total is recomputed."""
    try:
        order = composition.make_get_order().execute(order_id)
    except OrderNotFound as exc:
        messages.error(request, str(exc))
        return redirect("orders_web:list")

    if request.method == "POST":
        form = OrderForm(request.POST)
        formset = OrderItemFormSet(request.POST, prefix="items")
        if form.is_valid() and formset.is_valid():
            try:
                composition.make_edit_items().execute(
                    EditItemsInput(
                        order_id=order_id,
                        items=_items_from_formset(formset),
                    )
                )
            except DomainError as exc:
                messages.error(request, str(exc))
            else:
                messages.success(request, f"Заказ #{order_id} обновлён.")
                return redirect("orders_web:list")
    else:
        form = OrderForm(initial={"table_number": order.table_number})
        initial_items = [
            {"name": item.name, "price": item.price} for item in order.items
        ]
        formset = OrderItemFormSet(prefix="items", initial=initial_items)

    context = {"form": form, "formset": formset, "mode": "edit", "order": order}
    return render(request, "orders/form.html", context)


def order_delete(request: HttpRequest, order_id: int) -> HttpResponse:
    """Confirm and delete an order."""
    if request.method == "POST":
        try:
            composition.make_delete_order().execute(order_id)
        except OrderNotFound as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, f"Заказ #{order_id} удалён.")
        return redirect("orders_web:list")

    try:
        order = composition.make_get_order().execute(order_id)
    except OrderNotFound as exc:
        messages.error(request, str(exc))
        return redirect("orders_web:list")

    return render(request, "orders/confirm_delete.html", {"order": order})


def order_change_status(request: HttpRequest, order_id: int) -> HttpResponse:
    """Change an order's status (POST from the list row)."""
    if request.method == "POST":
        new_status = request.POST.get("status", "")
        try:
            composition.make_change_status().execute(order_id, new_status)
        except DomainError as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, f"Статус заказа #{order_id} обновлён.")
    return redirect("orders_web:list")


def revenue(request: HttpRequest) -> HttpResponse:
    """Show the total revenue of paid orders for the shift."""
    report = composition.make_shift_revenue().execute()
    return render(request, "orders/revenue.html", {"report": report})
