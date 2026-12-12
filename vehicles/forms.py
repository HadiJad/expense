"""فرم‌های خودرو: وسیله + هزینهٔ خودرو (تاریخ/ساعت شمسی)."""
from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.jalali import parse_amount
from core.jalali_form_fields import ClockTimeInput, JalaliDateField, JalaliTimeField

from .models import CarExpense, Vehicle

_INPUT = {"class": "form-control", "dir": "ltr"}
_SELECT = {"class": "form-control"}
_NOTE = {"class": "form-control", "rows": 2, "dir": "rtl"}


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ["name", "plate", "note"]
        widgets = {
            "name": forms.TextInput(attrs=_INPUT),
            "plate": forms.TextInput(attrs={**_INPUT, "placeholder": "۱۲ب۳۴۵ ایران ۲۲"}),
            "note": forms.Textarea(attrs=_NOTE),
        }


class CarExpenseForm(forms.ModelForm):
    date = JalaliDateField(label=_("Date (Jalali)"), initial=timezone.localdate)
    time = JalaliTimeField(label=_("Time"), required=False, widget=ClockTimeInput)
    amount = forms.CharField(label=_("Amount"), widget=forms.TextInput(attrs=_INPUT))
    odometer = forms.CharField(
        label=_("Odometer (km)"), required=False, widget=forms.TextInput(attrs=_INPUT)
    )

    class Meta:
        model = CarExpense
        fields = ["vehicle", "date", "time", "category", "item_name", "amount", "odometer", "note"]
        widgets = {
            "vehicle": forms.Select(attrs=_SELECT),
            "category": forms.Select(attrs=_SELECT),
            "item_name": forms.TextInput(attrs=_INPUT),
            "note": forms.Textarea(attrs=_NOTE),
        }

    def clean_amount(self):
        parsed = parse_amount(self.cleaned_data.get("amount"))
        if parsed is None:
            raise forms.ValidationError(_("Invalid amount. Example: 500,000"))
        return parsed

    def clean_odometer(self):
        raw = (self.cleaned_data.get("odometer") or "").strip()
        if not raw:
            return None
        parsed = parse_amount(raw)
        if parsed is None:
            raise forms.ValidationError(_("Invalid odometer value."))
        return parsed
