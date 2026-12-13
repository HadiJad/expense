"""نماهای خودرو: مدیریت وسیله‌ها و هزینه‌های خودرو + جمع‌های هر وسیله."""
from django.contrib import messages
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.filters import (
    filter_date_range,
    filter_exact,
    filter_number,
    filter_text,
    filter_time_range,
    text_value,
)
from core.jalali import jalali_month_range, jalali_parts, parse_amount, parse_jalali_soft, parse_time_text
from core.jalali_utils import month_names_local, num_local

from .forms import CarExpenseForm, VehicleForm
from .models import CarExpense, Vehicle


def _param_int(get, name, default=0):
    try:
        return int(get.get(name) or default)
    except (TypeError, ValueError):
        return default


def _period_queryset(request):
    """فیلتر بازهٔ زمانی/نوع/جست‌وجو (بدون فیلتر وسیله) — پایهٔ لیست و جمع‌ها."""
    today = timezone.localdate()
    jy, jm = jalali_parts(today)
    year = _param_int(request.GET, "y", jy)
    month = _param_int(request.GET, "m", jm)
    date_from = parse_jalali_soft(request.GET.get("from", ""))
    date_to = parse_jalali_soft(request.GET.get("to", ""))
    qs = CarExpense.objects.all()
    f_date_from = text_value(request.GET, "f_date_from")
    f_date_to = text_value(request.GET, "f_date_to")
    if date_from or date_to:
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)
        month = 0
    elif not (f_date_from or f_date_to):
        month = month if 1 <= month <= 12 else jm
        start, end = jalali_month_range(year, month)
        qs = qs.filter(date__range=(start, end))

    if f_date_from or f_date_to:
        qs = filter_date_range(qs, "date", f_date_from, f_date_to, date_lookup=False)
        month = 0
    qs = filter_time_range(
        qs, "time", text_value(request.GET, "f_time_from"), text_value(request.GET, "f_time_to")
    )
    qs = filter_text(qs, "vehicle__name", text_value(request.GET, "f_vehicle"))
    f_category = text_value(request.GET, "f_category")
    allowed_categories = {choice for choice, _label in CarExpense.Category.choices}
    if f_category in allowed_categories:
        qs = filter_exact(qs, "category", f_category)
    qs = filter_text(qs, "item_name", text_value(request.GET, "f_item"))
    qs = filter_number(qs, "pk", text_value(request.GET, "f_id"))
    qs = filter_number(qs, "amount", text_value(request.GET, "f_amount"))
    qs = filter_number(qs, "odometer", text_value(request.GET, "f_odometer"))

    category = (request.GET.get("category") or "").strip()
    if category:
        qs = qs.filter(category=category)
    query = (request.GET.get("q") or "").strip()
    if query:
        qs = qs.filter(Q(item_name__icontains=query) | Q(note__icontains=query))
    total = qs.aggregate(Sum("amount"))["amount__sum"] or 0
    return qs, total, year, month


def car_list(request):
    base, total, year, month = _period_queryset(request)
    vehicle_id = _param_int(request.GET, "vehicle")
    expenses = base.filter(vehicle_id=vehicle_id) if vehicle_id else base
    per_vehicle = list(
        base.values("vehicle_id", "vehicle__name", "vehicle__plate")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    pv_vehicle = text_value(request.GET, "pv_vehicle").lower()
    if pv_vehicle:
        per_vehicle = [
            row for row in per_vehicle if pv_vehicle in row["vehicle__name"].lower()
        ]
    pv_total = parse_amount(request.GET.get("pv_total", ""))
    if pv_total is not None:
        per_vehicle = [row for row in per_vehicle if row["total"] == pv_total]
    month_names = month_names_local()
    return render(
        request,
        "vehicles/car_list.html",
        {
            "expenses": expenses.select_related("vehicle")[:300],
            "total": total,
            "per_vehicle": per_vehicle,
            "vehicles": Vehicle.objects.all(),
            "selected_vehicle": vehicle_id,
            "selected_category": request.GET.get("category", ""),
            "categories": CarExpense.Category.choices,
            "years": list(range(year - 5, year + 2))[::-1],
            "year": year,
            "months": [{"value": i, "name": month_names[i - 1]} for i in range(1, 13)],
            "month": month,
            "date_from": request.GET.get("from", ""),
            "date_to": request.GET.get("to", ""),
            "query": request.GET.get("q", ""),
        },
    )


def car_create(request):
    initial = {}
    if request.GET.get("vehicle"):
        initial["vehicle"] = request.GET["vehicle"]
    form = CarExpenseForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Car expense saved; the maintenance schedule was updated."))
        return redirect("car_list")
    return render(request, "vehicles/car_form.html", {"form": form, "title": _("Add car expense")})


def car_edit(request, pk):
    obj = get_object_or_404(CarExpense, pk=pk)
    form = CarExpenseForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Changes saved; the maintenance schedule was updated."))
        return redirect("car_list")
    return render(
        request,
        "vehicles/car_form.html",
        {"form": form, "title": _("Edit: %(item)s") % {"item": obj.item_name}},
    )


def car_delete(request, pk):
    if request.method == "POST":
        get_object_or_404(CarExpense, pk=pk).delete()
        messages.info(request, _("Car expense deleted."))
    return redirect("car_list")


# ---------- مدیریت وسیله ----------


def vehicle_list(request):
    return render(
        request,
        "vehicles/vehicle_list.html",
        {"vehicles": Vehicle.objects.all(), "form": VehicleForm()},
    )


def vehicle_create(request):
    """افزودن وسیله — از فرم تمام‌صفحه یا مودالِ لیست (درخواست AJAX)."""
    ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"
    if request.method == "POST":
        form = VehicleForm(request.POST)
        if form.is_valid():
            obj = form.save()
            messages.success(request, _("Vehicle '%(name)s' saved.") % {"name": obj.name})
            if ajax:
                return JsonResponse({"ok": True})
            return redirect("vehicle_list")
        if ajax:
            return render(
                request,
                "vehicles/_vehicle_form_fields.html",
                {"form": form},
                status=400,
            )
    else:
        form = VehicleForm()
    return render(
        request,
        "vehicles/vehicle_form.html",
        {"form": form, "title": _("Add new vehicle")},
    )


def vehicle_edit(request, pk):
    obj = get_object_or_404(Vehicle, pk=pk)
    form = VehicleForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Vehicle updated."))
        return redirect("vehicle_list")
    return render(
        request,
        "vehicles/vehicle_form.html",
        {"form": form, "title": _("Edit vehicle: %(name)s") % {"name": obj.name}},
    )


def vehicle_delete(request, pk):
    if request.method == "POST":
        obj = get_object_or_404(Vehicle, pk=pk)
        obj.delete()
        messages.info(request, _("Vehicle '%(name)s' and all related expenses were deleted.") % {"name": obj.name})
    return redirect("vehicle_list")
