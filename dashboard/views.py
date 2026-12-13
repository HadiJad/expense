"""نماهای داشبورد: کارت‌های یادآور، نمودار هزینه/درآمد، ثبت درآمد، JSON یادآور و تنظیمات."""
import datetime

import jdatetime

from django.contrib import messages
from django.db.models import ProtectedError, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from core.jalali import jalali_month_range, jalali_parts, parse_amount, parse_jalali_soft, parse_time_text
from core.jalali_utils import is_fa_lang, jalali_datetime, month_names_local, num_local
from expenses.models import Category, Expense, Income
from vehicles.models import CarExpense, MaintenanceSchedule, MaintenanceType, Vehicle

from .models import DashboardSetting


def _param_int(get, name, default=0):
    try:
        return int(get.get(name) or default)
    except (TypeError, ValueError):
        return default


def ensure_dashboard_settings():
    """برای هر نوع نگهداری، ردیف تنظیم داشبورد بساز (پیش‌فرض: روشن)."""
    for maintenance_type in MaintenanceType.objects.all():
        DashboardSetting.objects.get_or_create(
            maintenance_type=maintenance_type, defaults={"enabled": True}
        )


def _cards():
    """کارت‌های یادآور (انواع روشن، انجام‌نشده) — مرتب بر اساس نزدیکی موعد."""
    ensure_dashboard_settings()
    today = timezone.localdate()
    schedules = (
        MaintenanceSchedule.objects.filter(
            done=False,
            show_on_dashboard=True,
            type__dashboard_setting__enabled=True,
        )
        .select_related("vehicle", "type")
    )
    cards = []
    for schedule in schedules:
        days = (schedule.next_due_date - today).days
        period = f"{schedule.type.name} ({schedule.vehicle})"
        n = num_local(abs(days))
        if days < 0:
            text = _("%(n)s days overdue for %(period)s") % {"n": n, "period": period}
            cls = "red overdue"
        elif days <= 7:
            text = (
                (_("%(n)s days left until %(period)s") % {"n": n, "period": period})
                if days
                else (_("Today: %(period)s") % {"period": period})
            )
            cls = "red"
        elif days <= 30:
            text = _("%(n)s days left until %(period)s") % {"n": n, "period": period}
            cls = "yellow"
        else:
            text = _("%(n)s days left until %(period)s") % {"n": n, "period": period}
            cls = "green"
        cards.append(
            {
                "id": schedule.pk,
                "days": days,
                "text": text,
                "cls": cls,
                "type_name": schedule.type.name,
                "vehicle_name": schedule.vehicle.name,
                "next_due": schedule.next_due_date,
                "last_done": schedule.last_done_date,
                "interval": schedule.interval_days,
            }
        )
    cards.sort(key=lambda c: c["days"])
    return cards


def _recent(limit=50):
    """آیتم‌های اخیر (هزینهٔ عمومی + هزینهٔ خودرو + درآمد) ادغام‌شده."""
    mid_time = datetime.time(0, 0)
    items = []
    for expense in Expense.objects.all()[:limit]:
        items.append(
            {
                "date": expense.date,
                "time": expense.time or mid_time,
                "title": expense.item_name,
                "amount": expense.total,
                "kind": _("General"),
                "kind_key": "general",
                "income": False,
            }
        )
    for car_expense in CarExpense.objects.select_related("vehicle").all()[:limit]:
        items.append(
            {
                "date": car_expense.date,
                "time": car_expense.time or mid_time,
                "title": f"{car_expense.vehicle} — {car_expense.item_name}",
                "amount": car_expense.amount,
                "kind": _("Car"),
                "kind_key": "car",
                "income": False,
            }
        )
    for income in Income.objects.all()[:limit]:
        items.append(
            {
                "date": income.date,
                "time": income.time or mid_time,
                "title": income.title,
                "amount": income.amount,
                "kind": _("Income"),
                "kind_key": "income",
                "income": True,
            }
        )
    items.sort(key=lambda row: (row["date"], row["time"]), reverse=True)
    return items[:limit]


def _filter_recent(rows, get):
    """فیلتر ستونی جدول تراکنش‌های اخیر (داده‌ها در حافظه ادغام شده‌اند)."""
    date_from = parse_jalali_soft(get.get("f_date_from", ""))
    date_to = parse_jalali_soft(get.get("f_date_to", ""))
    time_from = parse_time_text(get.get("f_time_from", ""))
    time_to = parse_time_text(get.get("f_time_to", ""))
    kind = (get.get("f_kind") or "").strip()
    title = (get.get("f_title") or "").strip().lower()
    amount = parse_amount(get.get("f_amount", ""))
    result = []
    for row in rows:
        if date_from and row["date"] < date_from:
            continue
        if date_to and row["date"] > date_to:
            continue
        if time_from and row["time"] < time_from:
            continue
        if time_to and row["time"] > time_to:
            continue
        if kind == "income" and not row["income"]:
            continue
        if kind == "expense" and row["income"]:
            continue
        if kind == "general" and row["kind_key"] != "general":
            continue
        if kind == "car" and row["kind_key"] != "car":
            continue
        if title and title not in str(row["title"]).lower():
            continue
        if amount is not None and int(row["amount"] or 0) != amount:
            continue
        result.append(row)
    return result


def _month_daily_series(year, month):
    """سری روزانهٔ هزینه/درآمد یک ماه شمسی — برای نمودار داشبورد."""
    start, end = jalali_month_range(year, month)
    if month <= 6:
        days_count = 31
    elif month <= 11:
        days_count = 30
    else:
        days_count = 30 if jdatetime.date(year, 1, 1).isleap() else 29
    expense_daily = {}
    for row in Expense.objects.filter(date__range=(start, end)).values("date").annotate(s=Sum("total")):
        expense_daily[row["date"]] = int(row["s"] or 0)
    for row in CarExpense.objects.filter(date__range=(start, end)).values("date").annotate(s=Sum("amount")):
        expense_daily[row["date"]] = expense_daily.get(row["date"], 0) + int(row["s"] or 0)
    income_daily = {}
    for row in Income.objects.filter(date__range=(start, end)).values("date").annotate(s=Sum("amount")):
        income_daily[row["date"]] = int(row["s"] or 0)

    labels, expense_series, income_series = [], [], []
    for day in range(1, days_count + 1):
        g_date = jdatetime.date(year, month, day).togregorian()
        labels.append(num_local(day))
        expense_series.append(expense_daily.get(g_date, 0))
        income_series.append(income_daily.get(g_date, 0))
    return {
        "labels": labels,
        "expense": expense_series,
        "income": income_series,
        "fa": is_fa_lang(),
        "daysCount": days_count,
    }


def _shift_month(jy, jm, delta):
    """جابجایی ماه شمسی با delta — برای ناوبری نمودار داشبورد."""
    m = jm + delta
    y = jy
    if m < 1:
        m += 12
        y -= 1
    if m > 12:
        m -= 12
        y += 1
    return y, m


def dashboard(request):
    today = timezone.localdate()
    jy, jm = jalali_parts(today)
    year = _param_int(request.GET, "y", jy)
    month = _param_int(request.GET, "m", jm)
    month = month if 1 <= month <= 12 else jm
    start, end = jalali_month_range(year, month)

    month_general = (
        Expense.objects.filter(date__range=(start, end)).aggregate(Sum("total"))["total__sum"]
        or 0
    )
    month_car = (
        CarExpense.objects.filter(date__range=(start, end)).aggregate(Sum("amount"))["amount__sum"]
        or 0
    )
    month_income = (
        Income.objects.filter(date__range=(start, end)).aggregate(Sum("amount"))["amount__sum"]
        or 0
    )
    month_total = month_general + month_car
    py, pm = _shift_month(year, month, -1)
    ny, nm = _shift_month(year, month, +1)
    month_names = month_names_local()
    if is_fa_lang():
        period_label = f"{month_names[month - 1]} {num_local(year)}"
    else:
        period_label = f"{start:%b %d} – {end:%b %d, %Y}"
    return render(
        request,
        "dashboard/dashboard.html",
        {
            "cards": _cards(),
            "month_general": month_general,
            "month_car": month_car,
            "month_income": month_income,
            "month_total": month_total,
            "balance": month_income - month_total,
            "recent": _filter_recent(_recent(limit=50), request.GET)[:10],
            "today_j": today,
            "today_jalali": jalali_datetime(timezone.localtime(timezone.now())),
            "chart": _month_daily_series(year, month),
            "chart_period": period_label,
            "chart_year": year,
            "chart_month": month,
            "prev_y": py,
            "prev_m": pm,
            "next_y": ny,
            "next_m": nm,
            "is_current": (year, month) == (jy, jm),
        },
    )


def reminders_api(request):
    """JSON پایان کوچک برای یادآور مرورگر (صفحهٔ پایه هر ۶۰ ثانیه poll می‌کند)."""
    due = [card for card in _cards() if card["days"] <= 7]
    return JsonResponse(
        {
            "count": len(due),
            "items": [{"text": card["text"], "days": card["days"]} for card in due],
        }
    )


def schedule_update(request, pk):
    """دکمهٔ «انجام شد» یا هدایت تاریخ از داشبورد."""
    schedule = get_object_or_404(MaintenanceSchedule, pk=pk)
    if request.method == "POST":
        if request.POST.get("action") == "done":
            schedule.done = True
            schedule.save(update_fields=["done"])
            messages.success(
                request,
                _("%(type)s of vehicle %(vehicle)s was done.")
                % {"type": schedule.type.name, "vehicle": schedule.vehicle},
            )
        else:
            parsed = parse_jalali_soft(request.POST.get("next_due", ""))
            if parsed:
                schedule.next_due_date = parsed
                schedule.done = False
                schedule.show_on_dashboard = True
                schedule.save(update_fields=["next_due_date", "done", "show_on_dashboard"])
                messages.success(request, _("Next due date updated."))
            else:
                messages.error(
                    request,
                    _("Invalid date format. Example: 1404/05/12"),
                )
    target = request.POST.get("next")
    if target in ("", None):
        target = reverse("dashboard")
    return redirect(target)


def settings(request):
    """تنظیمات: نوع‌های نگهداری، دسته‌ها، سوییچ داشبورد (+فرگمنت خودرو)."""
    ensure_dashboard_settings()
    if request.method == "POST":
        section = request.POST.get("section")
        action = request.POST.get("action")
        pk_raw = request.POST.get("pk") or ""

        if section == "toggles":
            for setting in DashboardSetting.objects.all():
                setting.enabled = request.POST.get(f"enabled_{setting.pk}") == "on"
                setting.save(update_fields=["enabled"])
            messages.success(request, _("Dashboard switches saved."))

        elif section == "category":
            name = (request.POST.get("name") or "").strip()
            if action == "delete":
                try:
                    category = Category.objects.get(pk=pk_raw)
                    category.delete()
                    messages.info(request, _('Category "%(name)s" deleted.') % {"name": category.name})
                except Category.DoesNotExist:
                    messages.error(request, _("Category not found."))
                except ProtectedError:
                    messages.error(
                        request,
                        _("First move or delete the expenses of this category."),
                    )
            elif not name:
                messages.error(request, _("Category name cannot be empty."))
            elif action == "add":
                if Category.objects.filter(name=name).exists():
                    messages.error(request, _("This category already exists."))
                else:
                    Category.objects.create(name=name)
                    messages.success(
                        request, _('Category "%(name)s" added.') % {"name": name}
                    )
            elif action == "save":
                category = get_object_or_404(Category, pk=pk_raw)
                if Category.objects.filter(name=name).exclude(pk=category.pk).exists():
                    messages.error(request, _("This name is used by another category."))
                else:
                    category.name = name
                    category.save()
                    messages.success(request, _("Category saved."))

        elif section == "type":
            name = (request.POST.get("name") or "").strip()
            interval = parse_amount(request.POST.get("interval", "0")) or 0
            if action == "delete":
                try:
                    maintenance_type = MaintenanceType.objects.get(pk=pk_raw)
                    maintenance_type.delete()
                    messages.info(request, _('Type "%(name)s" deleted.') % {"name": maintenance_type.name})
                except MaintenanceType.DoesNotExist:
                    messages.error(request, _("Type not found."))
                except ProtectedError:
                    messages.error(
                        request,
                        _("This type is used in maintenance schedules; delete those schedules first."),
                    )
            elif not name or interval <= 0:
                messages.error(request, _("Name and a positive (days) interval are required."))
            elif action == "add":
                if MaintenanceType.objects.filter(name=name).exists():
                    messages.error(request, _("This type already exists."))
                else:
                    MaintenanceType.objects.create(name=name, default_interval_days=interval)
                    messages.success(request, _('Type "%(name)s" added.') % {"name": name})
            elif action == "save":
                maintenance_type = get_object_or_404(MaintenanceType, pk=pk_raw)
                if MaintenanceType.objects.filter(name=name).exclude(pk=maintenance_type.pk).exists():
                    messages.error(request, _("This name is used by another type."))
                else:
                    maintenance_type.name = name
                    maintenance_type.default_interval_days = int(interval)
                    maintenance_type.save()
                    messages.success(request, _("Type saved."))

        return redirect("settings")

    dashboard_flags = {s.maintenance_type_id: s for s in DashboardSetting.objects.all()}
    types = []
    for maintenance_type in MaintenanceType.objects.all():
        setting = dashboard_flags.get(maintenance_type.pk)
        types.append(
            {
                "obj": maintenance_type,
                "setting": setting,
                "enabled": setting.enabled if setting else True,
            }
        )
    return render(
        request,
        "dashboard/settings.html",
        {
            "category_list": Category.objects.all(),
            "type_rows": types,
            "vehicles": Vehicle.objects.all(),
        },
    )
