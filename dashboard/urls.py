from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/reminders/", views.reminders_api, name="reminders_api"),
    path("schedule/<int:pk>/update/", views.schedule_update, name="schedule_update"),
    path("settings/", views.settings, name="settings"),
]
