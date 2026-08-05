"""Forms for the web inbound adapter.

Plain (non-ORM) forms: they collect and validate transport input, which the
views turn into use-case DTOs. The domain performs the authoritative
validation; these forms provide friendly, field-level UI feedback.
"""

from __future__ import annotations

from decimal import Decimal

from django import forms
from django.forms import formset_factory


class OrderForm(forms.Form):
    """Top-level order fields."""

    table_number = forms.IntegerField(
        label="Номер стола",
        min_value=1,
        widget=forms.NumberInput(attrs={"class": "field", "min": 1}),
    )


class OrderItemForm(forms.Form):
    """A single dish line."""

    name = forms.CharField(
        label="Блюдо",
        max_length=200,
        widget=forms.TextInput(attrs={"class": "field", "placeholder": "Название"}),
    )
    price = forms.DecimalField(
        label="Цена",
        min_value=Decimal("0"),
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={"class": "field", "step": "0.01", "min": 0}),
    )


#: Formset of dish lines; requires at least one non-empty row.
OrderItemFormSet = formset_factory(
    OrderItemForm,
    extra=1,
    min_num=1,
    validate_min=True,
    can_delete=True,
)
