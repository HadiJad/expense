"""Middleware: default language, idle timeout and microphone permissions."""
from datetime import datetime

from django.conf import settings
from django.contrib.auth import logout
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils import timezone, translation


def _set_language_cookie(response, language):
    """Persist the language choice with the standard Django cookie options."""
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME,
        language,
        max_age=settings.LANGUAGE_COOKIE_AGE,
        path=settings.LANGUAGE_COOKIE_PATH,
        domain=settings.LANGUAGE_COOKIE_DOMAIN,
        secure=settings.LANGUAGE_COOKIE_SECURE,
        httponly=settings.LANGUAGE_COOKIE_HTTPONLY,
        samesite=settings.LANGUAGE_COOKIE_SAMESITE,
    )


class GeoLanguageFallbackMiddleware:
    """Choose the first-visit language from the visitor IP.

    An explicit language cookie always wins (LocaleMiddleware already
    activated it). Without a cookie, Iranian and local/LAN addresses get the
    site default (Persian) and public non-Iranian addresses get English.
    No network request is made on the request path. The chosen language is
    stored in the standard language cookie so later requests skip the lookup.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        chosen = None
        if not request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME):
            from core.geo import language_for_request

            chosen = language_for_request(request)
            translation.activate(chosen)
            request.LANGUAGE_CODE = chosen

        response = self.get_response(request)

        # Do not overwrite an explicit cookie written by the view (for example
        # the language toggle when it is opened as the very first request).
        if chosen and settings.LANGUAGE_COOKIE_NAME not in response.cookies:
            _set_language_cookie(response, chosen)
        return response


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
