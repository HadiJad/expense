"""
فیلدهای فرمِ تاریخ شمسی — مشترک بین فرم‌های ثبت سریع (tracking) و فیلترهای گزارش (reports).

قواعد:
- نمایش/خواندن در فارسی همیشه شمسی («۱۴۰۴/۰۸/۱۹ ۱۴:۳۵»)
- در انگلیسی: تاریخ میلادی با input بومی مرورگر (type=date/time) و ارقام لاتین
- تبدیل به میلادیِ آگاه-به-وقت تهران داخل clean() و قبل از هر کوئری/ذخیره
- تاریخ نامعتبر (مثلاً روز ۳۱ در ماه ۳۰ روزه) → خطای اعتبارسنجی فارسی/انگلیسی
- نقطهٔ واحد پیاده‌سازی: منطق پارس در core.jalali_utils است و اینجا فقط لایهٔ فرم است.
- ساعت: ویجت گردان (clock dial — static/js/clock_picker.js) روی input با data-clock
"""
from __future__ import annotations

from datetime import date, datetime, time as dtime

from django import forms
from django.utils import timezone
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _lazy

from core.jalali_utils import (
    JalaliParseError,
    is_fa_lang,
    parse_jalali,
    to_latin_digits,
    to_persian_digits,
)


def _is_en() -> bool:
    return not is_fa_lang()


class JalaliDateTimeInput(forms.TextInput):
    """input متنی با نمایش شمسی (fa) یا تاریخ میلادی بومی (en).

    fa: dir=ltr برای تایپ راحت قالب عددی + تقویم بازشونده جلالی
    en: input بومی type=date (تقویم مرورگر، قالب میلادی ISO)
    """

    def __init__(self, *, date_only: bool = False, **kwargs):
        self.date_only = date_only
        placeholder = "مثلاً ۱۴۰۴/۰۸/۱۹" if date_only else "مثلاً ۱۴۰۴/۰۸/۱۹ ۱۴:۳۵"
        attrs = kwargs.pop("attrs", {})
        attrs.setdefault("class", "form-control jalali-input")
        attrs.setdefault("dir", "ltr")
        attrs.setdefault("placeholder", placeholder)
        attrs.setdefault("autocomplete", "off")
        attrs.setdefault("inputmode", "numeric")
        # تقویم بازشونده (کلیک‌پذیر) — تایپ دستی همیشه فعال است
        attrs.setdefault("data-jalali-datepicker", "1")
        if date_only:
            attrs["data-date-only"] = "1"
        super().__init__(attrs, **kwargs)

    def get_context(self, name, value, attrs):
        """در انگلیسی: input بومی تاریخ/ساعت مرورگر؛ در فارسی: تقویم جلالی."""
        ctx = super().get_context(name, value, attrs)
        widget_attrs = ctx["widget"]["attrs"]
        if _is_en():
            if self.date_only:
                widget_attrs["type"] = "date"
                widget_attrs.pop("data-jalali-datepicker", None)
                widget_attrs.pop("data-date-only", None)
                widget_attrs.pop("inputmode", None)
                widget_attrs.pop("placeholder", None)
        return ctx

    def format_value(self, value):
        """fa: نمایش شمسی — en: میلادی ISO (با ماژول مشترک، متقارن با parse_jalali)."""
        from core.jalali_utils import jalali_input_date

        if value in (None, ""):
            return None
        if isinstance(value, datetime):
            return jalali_input_date(value) if self.date_only else f"{timezone.localtime(value):%Y-%m-%d %H:%M}"
        if isinstance(value, date):
            return jalali_input_date(value) if is_fa_lang() else f"{value:%Y-%m-%d}"
        return str(value)


class JalaliDateTimeField(forms.Field):
    """
    فیلد تاریخ/ساعت شمسی.

    - خروجی همیشه datetimeِ آگاه-به-تهران است (بدون ساعت → شروع همان روز).
    - whole_day_end=True (برای فیلترهای «تا تاریخ»): بدون جزء ساعت → ۲۳:۵۹:۵۹
      تا کل روزِ پایانی در بازه بیاید.
    """

    widget = JalaliDateTimeInput
    default_error_messages = {"invalid": _lazy("The entered date is invalid.")}

    def __init__(self, *, whole_day_end: bool = False, **kwargs):
        self.whole_day_end = whole_day_end
        super().__init__(**kwargs)

    def prepare_value(self, value):
        return value  # ویجت مقدار زبان‌آگاه می‌سازد

    def _start_of_day(self, day: date) -> datetime:
        return timezone.make_aware(datetime.combine(day, datetime.min.time()))

    def to_python(self, value):
        if value in (None, ""):
            return None
        if isinstance(value, datetime):
            return timezone.localtime(value)
        if isinstance(value, date):
            return self._start_of_day(value)
        try:
            result = parse_jalali(value, end_of_day=self.whole_day_end)
        except JalaliParseError as error:
            raise forms.ValidationError(str(error), code="invalid_jalali") from error
        if isinstance(result, date) and not isinstance(result, datetime):
            return self._start_of_day(result)
        return result


class JalaliDateField(JalaliDateTimeField):
    """فقط تاریخ («۱۴۰۴/۰۸/۱۹» در fa / «2025-10-16» در en) — خروجی date."""

    widget = JalaliDateTimeInput(date_only=True)

    def to_python(self, value):
        if value in (None, ""):
            return None
        if isinstance(value, datetime):
            return timezone.localdate(value)
        if isinstance(value, date):
            return value
        try:
            result = parse_jalali(value)
        except JalaliParseError as error:
            raise forms.ValidationError(str(error), code="invalid_jalali") from error
        return timezone.localdate(result) if isinstance(result, datetime) else result


class ClockTimeInput(forms.TextInput):
    """input ساعت با ویجت گردان (clock dial) — جایگزین پیکر قبلی ساعت.

    fa: مقدار نمایشی «۱۴:۳۵» با ارقام فارسی — en: «14:35» با ارقام لاتین.
    کلیک روی فیلد: ساعت گردان باز می‌شود (static/js/clock_picker.js).
    تایپ دستی همیشه فعال است (پارس سمت سرور ارقام فارسی/لاتین را می‌پذیرد).
    """

    def __init__(self, **kwargs):
        attrs = kwargs.pop("attrs", {})
        attrs.setdefault("class", "form-control clock-input")
        attrs.setdefault("dir", "ltr")
        attrs.setdefault("placeholder", "مثلاً ۱۴:۳۵")
        attrs.setdefault("autocomplete", "off")
        attrs.setdefault("inputmode", "numeric")
        attrs.setdefault("data-clock", "1")
        super().__init__(attrs, **kwargs)

    def get_context(self, name, value, attrs):
        ctx = super().get_context(name, value, attrs)
        widget_attrs = ctx["widget"]["attrs"]
        if _is_en():
            widget_attrs.pop("dir", None)
        return ctx

    def format_value(self, value):
        if value in (None, ""):
            return None
        if isinstance(value, dtime):
            s = f"{value.hour:02}:{value.minute:02}"
            if value.second:
                s += f":{value.second:02}"
            return to_persian_digits(s) if is_fa_lang() else s
        return str(value)


class JalaliTimeField(forms.Field):
    """فقط ساعت («۱۴:۳۵»؛ ارقام فارسی/لاتین) — خروجی datetime.time."""

    widget = ClockTimeInput
    default_error_messages = {"invalid": _lazy("The entered time is invalid. Example: 14:30")}

    def prepare_value(self, value):
        return value  # ویجت مقدار زبان‌آگاه می‌سازد

    def to_python(self, value):
        from core.jalali import parse_time_text

        if value in (None, ""):
            return None
        if isinstance(value, dtime):
            return value
        parsed = parse_time_text(to_latin_digits(str(value)))
        if parsed is None:
            raise forms.ValidationError(self.error_messages["invalid"], code="invalid_jalali")
        return parsed
