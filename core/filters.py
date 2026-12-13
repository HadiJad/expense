"""Whitelisted, server-side column filters shared by list pages.

Every filter is driven by a fixed field name from the view; user input never
becomes a field/lookup name. Dates accept both Jalali (``1404/05/12``) and
Gregorian ISO (``2026-12-13``) input, matching the active language picker.
"""
from __future__ import annotations

from decimal import Decimal

from core.jalali import parse_amount, parse_jalali_soft, parse_qty, parse_time_text


def text_value(get, key: str) -> str:
    return (get.get(key) or "").strip()


def filter_text(qs, field: str, value: str):
    value = (value or "").strip()
    return qs.filter(**{f"{field}__icontains": value}) if value else qs


def filter_exact(qs, field: str, value: str):
    value = (value or "").strip()
    return qs.filter(**{field: value}) if value else qs


def filter_number(qs, field: str, value: str, *, parser=parse_amount):
    raw = (value or "").strip()
    if not raw:
        return qs
    parsed = parser(raw)
    if parsed is None:
        return qs
    return qs.filter(**{field: parsed})


def filter_date_range(qs, field: str, start_raw: str, end_raw: str, *, date_lookup: bool = True):
    """Apply an inclusive date range. ``date_lookup`` uses ``field__date``."""
    suffix = "__date" if date_lookup else ""
    start = parse_jalali_soft((start_raw or "").strip())
    end = parse_jalali_soft((end_raw or "").strip())
    if start:
        qs = qs.filter(**{f"{field}{suffix}__gte": start})
    if end:
        qs = qs.filter(**{f"{field}{suffix}__lte": end})
    return qs


def filter_time_range(qs, field: str, start_raw: str, end_raw: str):
    start = parse_time_text((start_raw or "").strip())
    end = parse_time_text((end_raw or "").strip())
    if start:
        qs = qs.filter(**{f"{field}__gte": start})
    if end:
        qs = qs.filter(**{f"{field}__lte": end})
    return qs


def filter_decimal(qs, field: str, value: str):
    raw = (value or "").strip()
    if not raw:
        return qs
    parsed = parse_qty(raw)
    if parsed is None:
        return qs
    return qs.filter(**{field: Decimal(parsed)})
