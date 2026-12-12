from django.contrib import admin

from core.jalali_admin import JalaliModelAdmin
from .models import Category, Expense, Invoice, InvoiceLine


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Expense)
class ExpenseAdmin(JalaliModelAdmin, admin.ModelAdmin):
    list_display = ("date", "time", "item_name", "category", "qty", "unit_price", "total")
    list_filter = ("category", "date")
    search_fields = ("item_name", "note")


@admin.register(Invoice)
class InvoiceAdmin(JalaliModelAdmin, admin.ModelAdmin):
    list_display = ("uploaded_at", "invoice_date", "invoice_time", "status")
    list_filter = ("status",)


@admin.register(InvoiceLine)
class InvoiceLineAdmin(admin.ModelAdmin):
    list_display = ("invoice", "item_name", "qty", "unit_price", "total")
    search_fields = ("item_name",)
