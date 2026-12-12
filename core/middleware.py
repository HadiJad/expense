"""Middleware: default language, idle timeout and microphone permissions."""
from datetime import datetime

from django.conf import settings
from django.contrib.auth import logout
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils import timezone, translation


class ForceDefaultLanguageMiddleware:
    """Activate the site default language when no language cookie is set."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME):
            translation.activate(settings.LANGUAGE_CODE)
            request.LANGUAGE_CODE = settings.LANGUAGE_CODE
        return self.get_response(request)


class IdleTimeoutMiddleware:
    """Log out authenticated users after IDLE_TIMEOUT_SECONDS of inactivity.

    Only real user requests refresh the session. Background polling
    (`/api/reminders/`), health checks, static/media and auth endpoints are
    exempt so an idle dashboard tab cannot keep the session alive forever.
    """

    EXEMPT_PREFIXES = (
        "/health",
        "/service-worker.js",
        "/static/",
        "/media/",
        "/offline/",
        "/accounts/login/",
        "/accounts/logout/",
    )
    # These endpoints may be polled by an open tab. They never refresh the
    # idle timer, but they still detect an expired session and return 401.
    NO_REFRESH_PREFIXES = ("/api/reminders/",)

    def __init__(self, get_response):
        self.get_response = get_response

    @classmethod
    def _is_exempt(cls, path: str) -> bool:
        return any(path.startswith(prefix) for prefix in cls.EXEMPT_PREFIXES)

    @classmethod
    def _should_refresh(cls, path: str) -> bool:
        return not any(path.startswith(prefix) for prefix in cls.NO_REFRESH_PREFIXES)

    def __call__(self, request):
        if request.user.is_authenticated and not self._is_exempt(request.path):
            now = timezone.now()
            last_raw = request.session.get("last_activity")
            last = None
            if last_raw:
                try:
                    last = datetime.fromisoformat(last_raw)
                except (TypeError, ValueError):
                    last = None
            if last is not None:
                elapsed = (now - last).total_seconds()
                if elapsed > settings.IDLE_TIMEOUT_SECONDS:
                    logout(request)
                    if (
                        request.path.startswith("/api/")
                        or request.headers.get("x-requested-with") == "XMLHttpRequest"
                    ):
                        return JsonResponse({"detail": "session_expired"}, status=401)
                    return redirect(f"{settings.LOGIN_URL}?timeout=1")
            if self._should_refresh(request.path):
                request.session["last_activity"] = now.isoformat()
        return self.get_response(request)


class PermissionsPolicyMiddleware:
    """سرصفحهٔ Permissions-Policy: میکروفون برای خودِ سایت مجاز است.

    کروم و دیگر مرورگرها دسترسی میکروفون (Web Speech API) را فقط در
    «زمینهٔ امن» (https:// یا localhost) و با اجازهٔ صریح کاربر می‌دهند.
    این سرصفحه صراحتاً اعلام می‌کند که خودِ سایت (self) مجاز به استفاده
    از میکروفون است تا هیچ سیاست پیش‌فرضی جلوی درخواست دسترسی را نگیرد.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers["Permissions-Policy"] = "microphone=(self)"
        return response
