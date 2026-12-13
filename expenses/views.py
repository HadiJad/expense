"""نماهای هزینهٔ عمومی و فرایند فاکتور (آپلود → OCR → ویرایش ← تأیید) + درآمد."""
from decimal import Decimal

from django.contrib import messages
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.filters import (
    filter_date_range,
    filter_decimal,
    filter_number,
    filter_text,
    filter_time_range,
    text_value,
)
from core.jalali import (
    jalali_month_range,
    jalali_parts,
    parse_amount,
    parse_jalali_soft,
    parse_qty,
    parse_time_text,
)
from core.jalali_utils import month_names_local, num_local

from .forms import ExpenseForm, IncomeForm, InvoiceUploadForm
from .models import Category, Expense, Income, Invoice, InvoiceLine
from .ocr import parse_invoice_text, run_ocr


def _param_int(get, name, default=0):
    try:
        return int(get.get(name) or default)
    except (TypeError, ValueError):
        return default


def _filtered_expenses(request):
    """فیلتر لیست: ماه شمسی پیش‌فرض، یا بازهٔ از/تا، دسته، جست‌وجوی متنی + جمع.

    فیلترهای ستونی (زیر سرستون‌ها) با پیشوند ``f_`` جدا نگه داشته می‌شوند تا
    با فیلتر دورهٔ بالای صفحه تداخل نکنند.
    """
    today = timezone.localdate()
    jy, jm = jalali_parts(today)
    year = _param_int(request.GET, "y", jy)
    month = _param_int(request.GET, "m", jm)
    date_from = parse_jalali_soft(request.GET.get("from", ""))
    date_to = parse_jalali_soft(request.GET.get("to", ""))
    qs = Expense.objects.all()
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
    qs = filter_text(qs, "category__name", text_value(request.GET, "f_category"))
    qs = filter_text(qs, "item_name", text_value(request.GET, "f_item"))
    qs = filter_number(qs, "pk", text_value(request.GET, "f_id"))
    qs = filter_decimal(qs, "qty", text_value(request.GET, "f_qty"))
    qs = filter_number(qs, "unit_price", text_value(request.GET, "f_unit"))
    qs = filter_number(qs, "total", text_value(request.GET, "f_total"))

    category_id = _param_int(request.GET, "cat")
    query = (request.GET.get("q") or "").strip()
    if category_id:
        qs = qs.filter(category_id=category_id)
    if query:
        qs = qs.filter(Q(item_name__icontains=query) | Q(note__icontains=query))
    total = qs.aggregate(Sum("total"))["total__sum"] or 0
    return qs, total, year, month, date_from, date_to, category_id, query


def expense_list(request):
    qs, total, year, month, date_from, date_to, category_id, query = _filtered_expenses(request)
    month_names = month_names_local()
    months = [{"value": i, "name": month_names[i - 1]} for i in range(1, 13)]
    period_label = (
        f"{month_names[month - 1]} {num_local(year)}" if month else None
    )
    return render(
        request,
        "expenses/expense_list.html",
        {
            "expenses": qs[:300],
            "total": total,
            "categories": Category.objects.all(),
            "selected_category": category_id,
            "years": list(range(year - 5, year + 2))[::-1],
            "year": year,
            "months": months,
            "month": month,
            "date_from": request.GET.get("from", ""),
            "date_to": request.GET.get("to", ""),
            "query": query,
            "period_label": period_label,
        },
    )


def expense_create(request):
    form = ExpenseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("New expense saved."))
        return redirect("expense_list")
    return render(
        request,
        "expenses/expense_form.html",
        {"form": form, "title": _("Add expense"), "categories": Category.objects.all()},
    )


def expense_edit(request, pk):
    obj = get_object_or_404(Expense, pk=pk)
    form = ExpenseForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, _("Changes saved."))
        return redirect("expense_list")
    return render(
        request,
        "expenses/expense_form.html",
        {
            "form": form,
            "title": _("Edit: %(item)s") % {"item": obj.item_name},
            "categories": Category.objects.all(),
        },
    )


def expense_delete(request, pk):
    if request.method == "POST":
        obj = get_object_or_404(Expense, pk=pk)
        obj.delete()
        messages.info(request, _("Expense deleted."))
        if request.POST.get("back") == "dashboard":
            return redirect("dashboard")
    return redirect("expense_list")


# ---------- درآمد ----------


def income_list(request):
    """صفحهٔ مستقل درآمد: ثبت، فهرست، فیلتر ستونی و حذف."""
    form = IncomeForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            messages.success(request, _("Income saved."))
            return redirect("income_list")
        for field_errors in form.errors.values():
            for error in field_errors:
                messages.error(request, error)

    qs = Income.objects.all()
    qs = filter_date_range(
        qs, "date",
        text_value(request.GET, "f_date_from"), text_value(request.GET, "f_date_to"),
        date_lookup=False,
    )
    qs = filter_time_range(
        qs, "time",
        text_value(request.GET, "f_time_from"), text_value(request.GET, "f_time_to"),
    )
    qs = filter_text(qs, "title", text_value(request.GET, "f_title"))
    qs = filter_text(qs, "note", text_value(request.GET, "f_note"))
    qs = filter_number(qs, "amount", text_value(request.GET, "f_amount"))
    total = qs.aggregate(Sum("amount"))["amount__sum"] or 0
    return render(
        request,
        "expenses/income_list.html",
        {"incomes": qs[:300], "total": total, "form": form},
    )


def income_add(request):
    """سازگاری با URL قدیمی؛ ثبت درآمد در صفحهٔ مستقل انجام می‌شود."""
    return income_list(request)


def income_delete(request, pk):
    if request.method == "POST":
        get_object_or_404(Income, pk=pk).delete()
        messages.info(request, _("Income deleted."))
    return redirect("income_list")


# ---------- فاکتور ----------


def invoice_upload(request):
    form = InvoiceUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        invoice = form.save(commit=False)
        invoice.status = Invoice.Status.PENDING
        invoice.save()
        text, error = run_ocr(invoice.image.path)
        parsed = parse_invoice_text(text) if text else {"date": None, "time": None, "lines": []}
        invoice.raw_text = text or ""
        invoice.invoice_date = parsed["date"]
        invoice.invoice_time = parsed["time"]
        invoice.status = Invoice.Status.PARSED if parsed["lines"] else Invoice.Status.PENDING
        invoice.save(update_fields=["raw_text", "invoice_date", "invoice_time", "status"])
        for line in parsed["lines"]:
            InvoiceLine.objects.create(
                invoice=invoice,
                item_name=line["item_name"],
                qty=line["qty"],
                unit_price=line["unit_price"],
                total=line["total"],
            )
        if error:
            messages.warning(
                request,
                _("%(error)s You can complete the data manually on the next page.")
                % {"error": error},
            )
        else:
            messages.success(request, _("Invoice recognized; review and confirm the data."))
        return redirect("invoice_review", pk=invoice.pk)
    pending = Invoice.objects.exclude(status=Invoice.Status.CONFIRMED)
    pending = filter_date_range(
        pending, "uploaded_at",
        text_value(request.GET, "f_uploaded_from"), text_value(request.GET, "f_uploaded_to"),
    )
    pending = filter_date_range(
        pending, "invoice_date",
        text_value(request.GET, "f_date_from"), text_value(request.GET, "f_date_to"),
        date_lookup=False,
    )
    status = (request.GET.get("f_status") or "").strip()
    if status in {choice for choice, _label in Invoice.Status.choices}:
        pending = pending.filter(status=status)
    pending = pending.order_by("-uploaded_at")[:20]
    return render(
        request,
        "expenses/invoice_upload.html",
        {"form": form, "pending": pending, "statuses": Invoice.Status.choices},
    )


def invoice_review(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.method == "POST":
        # ۱) به‌روزرسانی تاریخ/ساعت فاکتور (اختیاری)
        raw_date = (request.POST.get("invoice_date") or "").strip()
        raw_time = (request.POST.get("invoice_time") or "").strip()
        if raw_date:
            new_date = parse_jalali_soft(raw_date)
            if new_date:
                invoice.invoice_date = new_date
            else:
                messages.warning(request, _("Invalid date format; previous date kept."))
        if raw_time:
            new_time = parse_time_text(raw_time)
            if new_time:
                invoice.invoice_time = new_time
            else:
                messages.warning(request, _("Invalid time format; previous time kept."))
        invoice.save(update_fields=["invoice_date", "invoice_time"])

        # ۲) ویرایش/حذف ردیف‌های شناسایی‌شده
        for line in invoice.lines.all():
            if request.POST.get(f"remove_{line.pk}"):
                line.delete()
                continue
            item = (request.POST.get(f"item_{line.pk}") or "").strip()
            if not item:
                line.delete()
                continue
            line.item_name = item
            line.qty = parse_qty(request.POST.get(f"qty_{line.pk}", "1")) or Decimal("1")
            line.unit_price = parse_amount(request.POST.get(f"unit_{line.pk}", "0")) or 0
            if not request.POST.get(f"total_{line.pk}", "").strip():
                line.total = int(line.qty * line.unit_price)
            else:
                line.total = parse_amount(request.POST.get(f"total_{line.pk}", "0")) or 0
            line.save()

        # ۳) افزودن ردیف دستی
        new_item = (request.POST.get("new_item") or "").strip()
        if new_item:
            new_qty = parse_qty(request.POST.get("new_qty", "1")) or Decimal("1")
            new_unit = parse_amount(request.POST.get("new_unit", "0")) or 0
            raw_total = (request.POST.get("new_total") or "").strip()
            new_total = parse_amount(raw_total) if raw_total else int(new_qty * new_unit)
            InvoiceLine.objects.create(
                invoice=invoice, item_name=new_item, qty=new_qty, unit_price=new_unit, total=new_total or 0
            )

        # ۴) اقدام کاربر
        if request.POST.get("action") == "confirm":
            category = None
            category_id = _param_int(request.POST, "category")
            if category_id:
                category = Category.objects.filter(pk=category_id).first()
            created = invoice.convert_to_expenses(category)
            messages.success(
                request,
                _("Invoice confirmed; %(n)s line(s) were added to expenses.")
                % {"n": num_local(created)},
            )
            return redirect("expense_list")
        messages.info(
            request,
            _("Changes saved. Press the Confirm button to affect expenses."),
        )
        return redirect("invoice_review", pk=invoice.pk)

    return render(
        request,
        "expenses/invoice_review.html",
        {
            "invoice": invoice,
            "lines": invoice.lines.all(),
            "categories": Category.objects.all(),
            "default_category": Category.objects.first(),
        },
    )
