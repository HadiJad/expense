"""منطق به‌روزرسانی خودکار برنامهٔ نگهداری از روی هزینه‌های خودرو."""
from datetime import timedelta

from vehicles.models import CarExpense, MaintenanceSchedule, MaintenanceType

# بازهٔ پیش‌فرض برای نوعی که هنوز در تنظیمات ساخته نشده (روز)
DEFAULT_INTERVALS = {
    "تعویض روغن": 90,
    "باتری": 540,
    "تسمه تایم": 730,
    "لاستیک": 1095,
    "سرویس": 180,
}


def update_schedule_for_expense(expense):
    """اگر دستهٔ هزینه به نوع نگهداری نگاشت شود (روغن/باتری/لاستیک/تسمه تایم/سرویس)،
    برنامهٔ آن خودرو ایجاد یا به‌روز می‌شود:
      last_done = تاریخ هزینه، next_due = last + interval، done = False.
    خروجی: MaintenanceSchedule یا None."""
    type_name = CarExpense.MAINTENANCE_MAP.get(expense.category)
    if not type_name:
        return None
    maintenance_type, _ = MaintenanceType.objects.get_or_create(
        name=type_name,
        defaults={"default_interval_days": DEFAULT_INTERVALS[type_name]},
    )
    interval = maintenance_type.default_interval_days or DEFAULT_INTERVALS.get(
        type_name, 90
    )
    schedule, _ = MaintenanceSchedule.objects.get_or_create(
        vehicle=expense.vehicle,
        type=maintenance_type,
        defaults={
            "last_done_date": expense.date,
            "next_due_date": expense.date + timedelta(days=interval),
            "interval_days": interval,
        },
    )
    schedule.last_done_date = expense.date
    schedule.interval_days = schedule.interval_days or interval
    schedule.next_due_date = expense.date + timedelta(days=schedule.interval_days)
    schedule.done = False
    schedule.save()
    return schedule
