from django.urls import path

from . import views

urlpatterns = [
    path("expenses/", views.expense_list, name="expense_list"),
    path("expenses/add/", views.expense_create, name="expense_create"),
    path("expenses/<int:pk>/edit/", views.expense_edit, name="expense_edit"),
    path("expenses/<int:pk>/delete/", views.expense_delete, name="expense_delete"),
    path("incomes/", views.income_list, name="income_list"),
    path("incomes/add/", views.income_add, name="income_add"),
    path("incomes/<int:pk>/delete/", views.income_delete, name="income_delete"),
    path("invoices/upload/", views.invoice_upload, name="invoice_upload"),
    path("invoices/<int:pk>/review/", views.invoice_review, name="invoice_review"),
]
