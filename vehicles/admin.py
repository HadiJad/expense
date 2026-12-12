from django.contrib import admin

from core.jalali_admin import JalaliModelAdmin
from .models import CarExpense, MaintenanceSchedule, MaintenanceType, Vehicle


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("name", "plate")
    search_fields = ("name", "plate")


@admin.register(CarExpense)
class CarExpenseAdmin(JalaliModelAdmin, admin.ModelAdmin):
    list_display = ("date", "vehicle", "category", "item_name", "amount", "odometer")
    list_filter = ("category", "vehicle", "date")
    search_fields = ("item_name", "note")


@admin.register(MaintenanceType)
class MaintenanceTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "default_interval_days")


@admin.register(MaintenanceSchedule)
class MaintenanceScheduleAdmin(JalaliModelAdmin, admin.ModelAdmin):
    list_display = ("vehicle", "type", "last_done_date", "next_due_date", "done", "show_on_dashboard")
    list_filter = ("type", "vehicle", "done", "show_on_dashboard")
