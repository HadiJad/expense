# -*- coding: utf-8 -*-
"""دادهٔ نمونه برای دمو (اجرای یک‌بار):
    venv/bin/python manage.py shell --no-startup -c "exec(open('scripts/seed_demo.py', encoding='utf-8').read())"
"""
import datetime as dt

import jdatetime
from django.contrib.auth.models import User

from expenses.models import Category, Expense
from vehicles.models import CarExpense, MaintenanceType, Vehicle
from vehicles.services import update_schedule_for_expense

print(">>> seeding demo data")

# ---------- ادمین ----------
if not User.objects.filter(username="admin").exists():
    User.objects.create_superuser("admin", "admin@example.com", "admin+123456")
    print("superuser: admin / admin+123456")

# ---------- دسته‌ها ----------
for cat_name in ["خوراک", "پوشاک", "حمل‌ونقل", "سلامت", "تفریح", "متفرقه"]:
    Category.objects.get_or_create(name=cat_name)
print("categories:", list(Category.objects.values_list("name", flat=True)))

# ---------- انواع نگهداری (ویژگی D) ----------
for type_name, interval in [
    ("تعویض روغن", 30),
    ("باتری", 730),
    ("لاستیک", 200),
    ("تسمه تایم", 800),
    ("سرویس", 120),
]:
    MaintenanceType.objects.get_or_create(
        name=type_name, defaults={"default_interval_days": interval}
    )
print("maintenance types:", MaintenanceType.objects.count())

# ---------- وسیله‌ها ----------
for name, plate, note in [
    ("سمند سفید", "۱۲ب۳۴۵", "مصرفی روزمرهٔ خانه"),
    ("پژو ۲۰۶ آبی", "۹۸و۷۶۵", "ماشین دوم"),
]:
    Vehicle.objects.get_or_create(name=name, defaults={"plate": plate, "note": note})
print("vehicles:", Vehicle.objects.count())

# ---------- هزینه‌های نمونه ----------
today = jdatetime.date.today().togregorian()
rows = [
    ("خرید میوه و سبزی", 230_000, "خوراک"),
    ("کرایهٔ تاکسی اینترنت", 180_000, "حمل‌ونقل"),
    ("داروخانه", 320_000, "سلامت"),
]
for i, (item, price, cat_name) in enumerate(rows):
    date = today - dt.timedelta(days=i)
    Expense.objects.get_or_create(
        date=date,
        time=dt.time(10 + i, 5),
        defaults=dict(
            category=Category.objects.get(name=cat_name),
            item_name=item,
            qty=1,
            unit_price=price,
            total=price,
        ),
    )
car = Vehicle.objects.first()
CarExpense.objects.get_or_create(
    vehicle=car,
    date=today,
    defaults=dict(category="fuel", item_name="بنزین ۳۰ لیتری", amount=650_000, odometer=120_000),
)
CarExpense.objects.get_or_create(
    vehicle=car,
    date=today - dt.timedelta(days=3),
    defaults=dict(category="service", item_name="تعویض روغن موتور", amount=900_000, odometer=119_500),
)
for ce in CarExpense.objects.all():
    update_schedule_for_expense(ce)  # ساخت/به‌روزرسانی خودکار برنامهٔ نگهداری (ویژگی D)
print("expenses:", Expense.objects.count(), "| car_expenses:", CarExpense.objects.count())
print("✔ seed done")
