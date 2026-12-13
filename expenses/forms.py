"""فرم‌های هزینه/فاکتور/درآمد — ورودی تاریخ/ساعت شمسی (core.jalali_form_fields)."""
from decimal import Decimal

from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.jalali import parse_amount, parse_qty
from core.jalali_form_fields import ClockTimeInput, JalaliDateField, JalaliTimeField

from .models import Expense, Income, Invoice

_INPUT = {"class": "form-control", "dir": "ltr"}
_SELECT = {"class": "form-control"}


class ExpenseForm(forms.ModelForm):
    date = JalaliDateField(label=_("Date (Jalali)"), initial=timezone.localdate)
    time = JalaliTimeField(label=_("Time"), required=False, widget=ClockTimeInput)
    qty = forms.CharField(label=_("Qty"), required=False, widget=forms.TextInput(attrs=_INPUT))
    unit_price = forms.CharField(label=_("Unit price"), widget=forms.TextInput(attrs=_INPUT))

    class Meta:
        model = Expense
        fields = ["date", "time", "category", "item_name", "qty", "unit_price", "note"]
        widgets = {
            "category": forms.Select(attrs=_SELECT),
            "item_name": forms.TextInput(attrs=_INPUT),
            "note": forms.Textarea(attrs={**_INPUT, "rows": 2, "dir": "rtl"}),
        }

    def clean_qty(self):
        raw = (self.cleaned_data.get("qty") or "").strip()
        if not raw:
            return Decimal("1")
        parsed = parse_qty(raw)
        if parsed is None or parsed <= 0:
            raise forms.ValidationError(_("Invalid quantity."))
        return parsed

    def clean_unit_price(self):
        parsed = parse_amount(self.cleaned_data.get("unit_price"))
        if parsed is None:
            raise forms.ValidationError(_("Invalid amount. Example: 50,000"))
        return parsed

    def clean(self):
        cleaned = super().clean()
        qty, unit_price = cleaned.get("qty"), cleaned.get("unit_price")
        if qty is not None and unit_price is not None:
            self.instance.total = int(qty * unit_price)
        return cleaned


class IncomeForm(forms.ModelForm):
    """فرم ثبت درآمد — برای نمودار هزینه/درآمد داشبورد."""

    date = JalaliDateField(label=_("Date (Jalali)"), initial=timezone.localdate)
    time = JalaliTimeField(label=_("Time"), required=False, widget=ClockTimeInput)
    amount = forms.CharField(label=_("Amount"), widget=forms.TextInput(attrs=_INPUT))

    class Meta:
        model = Income
        fields = ["date", "time", "title", "amount", "note"]
        widgets = {
            "title": forms.TextInput(attrs=_INPUT),
            "note": forms.Textarea(attrs={"class": "form-control", "rows": 1}),
        }

    def clean_amount(self):
        parsed = parse_amount(self.cleaned_data.get("amount"))
        if parsed is None:
            raise forms.ValidationError(_("Invalid amount. Example: 50,000"))
        return parsed


class InvoiceUploadForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ["image"]
