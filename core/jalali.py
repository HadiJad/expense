"""اعداد/مبلغ/ساعت — توابع کمکی مشترک (ذخیرهٔ تاریخ در DB همیشه میلادی).

تاریخ شمسی: تنها نقطهٔ پیاده‌سازی parse/فرمت، core.jalali_utils است
(پورت‌شده از مرجع) و این ماژول فقط لایهٔ سازگاریِ نرم است (None به‌جای خطا).
"""
import datetime
import re
from decimal import Decimal, InvalidOperation

import jdatetime

from core.jalali_utils import (  # noqa: F401  (ری‌اکسپورت — نقطهٔ واحد پارس)
    FA_MONTHS,
    JalaliParseError,
    parse_jalali,
    parse_jalali_datetime,
    to_persian_digits,
    to_latin_digits,
)

MONTHS_FA = [FA_MONTHS[i] for i in range(1, 13)]

_DIGIT_MAP = {}
for _i, _ch in enumerate("۰۱۲۳۴۵۶۷۸۹"):
    _DIGIT_MAP[ord(_ch)] = str(_i)
for _i, _ch in enumerate("٠١٢٣٤٥٦٧٨٩"):  # ارقام عربیِ احتمالیِ خروجی OCR
    _DIGIT_MAP[ord(_ch)] = str(_i)
_FA_MAP = {ord(str(_i)): _ch for _i, _ch in enumerate("۰۱۲۳۴۵۶۷۸۹")}


def normalize_digits(text):
    """تبدیل ارقام فارسی/عربی به انگلیسی."""
    return str(text).translate(_DIGIT_MAP)


def fa_num(value):
    """تبدیل ارقام انگلیسی به فارسی."""
    return "" if value is None else str(value).translate(_FA_MAP)


def fa_money(value):
    """عدد با جداکنندهٔ هزارگان و ارقام فارسی: ۱۲٬۵۰۰٬۰۰۰"""
    if value in (None, ""):
        return ""
    try:
        n = int(str(value).replace("٬", "").replace(",", ""))
    except ValueError:
        return fa_num(value)
    return fa_num(f"{n:,}").replace(",", "٬")


def parse_jalali_soft(text):
    """مثل parse_jalali مرجع اما به‌جای خطا، None برمی‌گرداند (فیلترها/OCR)."""
    try:
        return parse_jalali(text)
    except JalaliParseError:
        return None


def parse_time_text(text):
    """'۱۴:۳۰' یا '14:30:05' → datetime.time | None."""
    s = normalize_digits(text).strip()
    m = re.fullmatch(r"(\d{1,2}):(\d{2})(?::(\d{1,2}))?", s)
    if not m:
        return None
    h, mi, sec = int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)
    if h > 23 or mi > 59 or sec > 59:
        return None
    return datetime.time(h, mi, sec)


def parse_amount(text):
    """'۵۰٬۰۰۰' / '50,000' / '50000' → 50000 | None."""
    s = (normalize_digits(text).strip()
         .replace("٬", "").replace("،", "").replace(",", "").replace("٫", ""))
    return int(s) if s.isdigit() else None


def parse_qty(text):
    s = (normalize_digits(text).strip()
         .replace("٫", ".").replace("٬", "").replace("،", "").replace(",", ""))
    if not s:
        return None
    try:
        d = Decimal(s)
    except InvalidOperation:
        return None
    return d if d >= 0 else None


def jtime_str(value):
    """time → ۱۴:۳۰ (یا ۱۴:۳۰:۰۵)."""
    if not value:
        return ""
    fmt = "%H:%M" if value.second == 0 and value.microsecond == 0 else "%H:%M:%S"
    return fa_num(value.strftime(fmt))


def jalali_month_range(jy, jm):
    """بازهٔ میلادیِ یک ماه شمسی: (ابتدای ماه، انتهای ماه)."""
    start = jdatetime.date(jy, jm, 1).togregorian()
    nxt = jdatetime.date(jy + 1, 1, 1) if jm == 12 else jdatetime.date(jy, jm + 1, 1)
    return start, nxt.togregorian() - datetime.timedelta(days=1)


def jalali_parts(value):
    """میلادی → (سال شمسی، ماه شمسی)."""
    if isinstance(value, datetime.datetime):
        value = value.date()
    j = jdatetime.date.fromgregorian(date=value)
    return j.year, j.month
