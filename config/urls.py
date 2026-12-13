from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path, re_path

from core import views as core_views
from core.forms import LoginForm
from core.views import protected_media

urlpatterns = [
    path("service-worker.js", core_views.service_worker, name="service_worker"),
    # fa/en language switch - the header toggle (GET is safe, no state change
    # beyond the language cookie).
    path("i18n/toggle/", core_views.language_toggle, name="language_toggle"),
    # Both variants: orchestrators usually probe exactly "/health".
    path("health", core_views.health, name="health"),
    path("health/", core_views.health),
    path("offline/", core_views.offline, name="offline"),
    # Uploaded invoice images are private: authenticated users only.
    re_path(r"^media/(?P<path>.*)$", protected_media, name="protected_media"),
    path("admin/", admin.site.urls),
    # ورود با فرم بومی‌سازی‌شده (برچسب/راهنما/خطا) — باید پیش از include بیاید.
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            authentication_form=LoginForm,
        ),
        name="login",
    ),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("dashboard.urls")),
    path("", include("expenses.urls")),
    path("", include("vehicles.urls")),
]
