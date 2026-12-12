"""
میکسین مشترک پنل مدیریت — همهٔ فیلدهای DateField/DateTimeField/TimeField مدل‌ها با
فرم فیلد شمسی (core.jalali_form_fields) رندر می‌شوند؛ یعنی در پنل مدیریت
هم ورودی و نمایش تاریخ شمسی است و پایگاه داده همیشه میلادی می‌ماند.

کلاس‌های ModelAdmin باید از JalaliModelAdmin ارث‌بری کنند.
"""

from django.contrib import admin
from django.db import models as django_models

from core.jalali import jtime_str
from core.jalali_form_fields import (
    ClockTimeInput,
    JalaliDateField,
    JalaliDateTimeField,
    JalaliDateTimeInput,
    JalaliTimeField,
)
from core.jalali_utils import jalali_datetime, jalali_input_date


class JalaliModelAdmin(admin.ModelAdmin):
    """تمام DateField/DateTimeField/TimeFieldهای مدل را به‌طور خودکار شمسی می‌کند."""

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if isinstance(db_field, django_models.DateTimeField):
            kwargs["form_class"] = JalaliDateTimeField
            kwargs["widget"] = JalaliDateTimeInput(attrs={"class": "vTextField jalali-input"})
        elif isinstance(db_field, django_models.DateField):
            kwargs["form_class"] = JalaliDateField
            kwargs["widget"] = JalaliDateTimeInput(
                date_only=True, attrs={"class": "vTextField jalali-input"}
            )
        elif isinstance(db_field, django_models.TimeField):
            kwargs["form_class"] = JalaliTimeField
            kwargs["widget"] = ClockTimeInput(attrs={"class": "vTextField clock-input"})
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    def get_list_display(self, request):
        lds = list(super().get_list_display(request))
        out = []
        for name in lds:
            field = None
            if isinstance(name, str):
                try:
                    field = self.model._meta.get_field(name)
                except Exception:
                    field = None
            if field is not None and isinstance(field, django_models.DateTimeField):
                out.append(self._datetime_display(name, field))
            elif field is not None and isinstance(field, django_models.TimeField):
                out.append(self._time_display(name, field))
            elif field is not None and isinstance(field, django_models.DateField):
                out.append(self._date_display(name, field))
            else:
                out.append(name)
        return out

    def _date_display(self, name, field):
        def display(obj):
            value = getattr(obj, name)
            return jalali_input_date(value) if value else "—"

        display.short_description = field.verbose_name
        display.admin_order_field = name  # مرتب‌سازی روی مقدار میلادی DB
        display.__name__ = f"jalali_{name}"
        return display

    def _datetime_display(self, name, field):
        def display(obj):
            value = getattr(obj, name)
            return jalali_datetime(value) if value else "—"

        display.short_description = field.verbose_name
        display.admin_order_field = name
        display.__name__ = f"jalali_{name}"
        return display

    def _time_display(self, name, field):
        def display(obj):
            value = getattr(obj, name)
            return jtime_str(value) if value else "—"

        display.short_description = field.verbose_name
        display.admin_order_field = name
        display.__name__ = f"jalali_{name}"
        return display
