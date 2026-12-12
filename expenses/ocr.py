# -*- coding: utf-8 -*-
"""سرویس OCR فاکتور با Tesseract (زبان fas) — بدون crash: هر خطا پیام دوستانه."""
import re
from decimal import Decimal

from django.utils.translation import gettext as _

from core.jalali import normalize_digits, parse_jalali_soft, parse_time_text

try:
    import pytesseract
except Exception:  # کتابخانه نصب نیست — ورود دستی فعال می‌ماند
    pytesseract = None

try:
    from PIL import Image, ImageOps
except Exception:
    Image = ImageOps = None

DATE_RE = re.compile(r"(\d{4})[/\-.](\d{1,2})[/\-.](\d{1,2})")
TIME_RE = re.compile(r"(?<!\d)(\d{1,2}):(\d{2})(?::(\d{1,2}))?(?!\d)")
SEP_RE = re.compile(r"(?<=\d)[٫٬،,.](?=\d)")  # جداکنندهٔ هزارگان فارسی/انگلیسی
NUM_RE = re.compile(r"\d+")


def run_ocr(image_path):
    """(متن شناسایی‌شده | پیام خطا) — هرگز استثنا پرتاب نمی‌کند."""
    if pytesseract is None or Image is None:
        return "", _("pytesseract/Pillow are not installed; enter the invoice manually.")
    try:
        with Image.open(image_path) as img:
            prepared = ImageOps.grayscale(img)
        text = pytesseract.image_to_string(prepared, lang="fas")
        return text.strip(), ""
    except FileNotFoundError:
        return "", _("Invoice image file not found; enter the invoice manually.")
    except Exception as exc:  # شامل TesseractNotFoundError
        msg = str(exc).lower()
        if "tesseract" in msg:
            return "", _(
                "The OCR engine (Tesseract) is not installed. To recognize automatically, install the system package:\n"
                "sudo apt install tesseract-ocr tesseract-ocr-fas\n"
                "For now you can enter the invoice manually."
            )
        return "", _("Reading the image failed; enter the invoice manually.")


def _find_date(text):
    m = DATE_RE.search(text)
    return parse_jalali_soft(m.group(0)) if m else None


def _find_time(text):
    m = TIME_RE.search(text)
    return parse_time_text(m.group(0)) if m else None


def _amounts(numbers):
    """حدس (تعداد، قیمت واحد، جمع) از اعداد یک ردیف فاکتور."""
    total = numbers[-1]
    if len(numbers) >= 3:
        q, u, t = numbers[-3], numbers[-2], numbers[-1]
        if q > 0 and abs(q * u - t) <= max(2, t // 100):
            return Decimal(q), u, t
    if len(numbers) >= 2 and numbers[0] <= 99:
        q = numbers[0]
        u = total // q if (q and total % q == 0) else numbers[1]
        return Decimal(q), u, total
    return Decimal("1"), total, total


def parse_invoice_text(raw_text):
    """متن OCR → {'date': date|None, 'time': time|None, 'lines': [{item_name, qty, unit_price, total}, ...]}"""
    text = normalize_digits(raw_text or "")
    flat = SEP_RE.sub("", text)
    date = _find_date(flat)
    time_found = _find_time(flat)
    lines = []
    for raw_line in flat.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        numbers = [int(x) for x in NUM_RE.findall(line)]
        name = re.sub(r"[\d٫٬،،.:/\-]+", " ", line)
        name = re.sub(r"\s+", " ", name).strip(" |:_=")
        if len(name) < 2 or not numbers:  # خط تاریخ/ساعت یا سرستون — رد شد
            continue
        qty, unit_price, total = _amounts(numbers)
        lines.append(
            {"item_name": name, "qty": qty, "unit_price": unit_price, "total": total}
        )
    return {"date": date, "time": time_found, "lines": lines}
