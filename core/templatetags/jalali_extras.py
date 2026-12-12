"""فیلترهای نمایش: جلالی/فارسی‌سازی — {{ e.date|jdate }} و ...

تنها نقطهٔ اتصال تمپلیت‌ها به core.jalali_utils (پورت‌شده از مرجع).
همهٔ فیلترها زبان‌آگاه‌اند: در فارسی ارقام/تاریخ شمسی، در انگلیسی
ارقام لاتین/تاریخ میلادی (core.jalali_utils.is_fa_lang).
"""
from django import template

from core.jalali import (
    fa_money,
    fa_num,
    jtime_str,
    normalize_digits,
)
from core.jalali_utils import (
    is_fa_lang,
    jalali_date,
    jalali_datetime,
    jalali_input_date,
)

register = template.Library()


@register.filter("jdate")
def jdate(value):
    """fa: DateField → ۱۲ آذر ۱۴۰۴ — en: 2025-12-02"""
    return jalali_date(value)


@register.filter("jdate_num")
def jdate_num(value):
    """fa: DateField → ۱۴۰۳/۰۵/۱۲ — en: 2025-12-02 (مقدار ورودی فرم)."""
    if value in (None, ""):
        return ""
    if not is_fa_lang():
        import datetime

        if isinstance(value, datetime.datetime):
            return f"{timezone_local(value):%Y-%m-%d}"
        return f"{value:%Y-%m-%d}"
    return jalali_input_date(value)


def timezone_local(value):
    from django.utils import timezone as _tz

    return _tz.localtime(value)


@register.filter("jtime")
def jtime(value):
    """fa: ۱۴:۳۰ — en: 14:30"""
    if value in (None, ""):
        return ""
    if not is_fa_lang():
        fmt = "%H:%M" if value.second == 0 and value.microsecond == 0 else "%H:%M:%S"
        return value.strftime(fmt)
    return jtime_str(value)


@register.filter("jdatetime")
def jdatetime_filter(value):
    """DateTimeField → fa «۲۵ مهر ۱۴۰۴، ساعت ۱۴:۰۵» / en «2025-10-16 14:05»."""
    return jalali_datetime(value)


@register.filter("money")
def money(value):
    """fa: ۱۲٬۵۰۰٬۰۰۰ — en: 12,500,000"""
    if value in (None, ""):
        return ""
    if not is_fa_lang():
        try:
            return f"{int(str(value).replace('٬', '').replace(',', '')):,}"
        except ValueError:
            return str(value)
    return fa_money(value)


@register.filter("fa")
def fa(value):
    """fa: ارقام فارسی — en: ارقام لاتین"""
    if not is_fa_lang():
        return "" if value is None else normalize_digits(value)
    return fa_num(value)


@register.filter("fa_qty")
def fa_qty(value):
    """تعداد: ۲ یا ۱٫۵ — بدون صفرهای تاکیدی (زبان‌آگاه)."""
    if value in (None, ""):
        return ""
    s = str(value)
    plain = int(s) if s.endswith(".0") else s
    return fa(plain)


@register.filter("jmonth")
def jmonth(value):
    from core.jalali import MONTHS_FA
    from core.jalali_utils import EN_MONTHS

    try:
        idx = int(value)
    except (TypeError, ValueError, IndexError):
        return ""
    if not is_fa_lang():
        return EN_MONTHS.get(idx, "")
    try:
        return MONTHS_FA[idx - 1]
    except IndexError:
        return ""


@register.filter("en")
def en(value):
    """ارقام فارسی → لاتین (برای input hidden/tag‌های فنی)."""
    return normalize_digits(value)
