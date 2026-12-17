from pathlib import Path

import jdatetime  # noqa: F401  (سازگاری استفاده‌های احتمالی)

from django.conf import settings
from django.contrib.auth.decorators import login_not_required, login_required
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils import translation
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_GET
from django.views.static import serve


@login_not_required
@require_GET
def service_worker(request):
    """سرویس‌ورکر در ریشهٔ سایت (اسکوپ '/') با هدر مجاز — برای حالت آفلاین."""
    path = Path(settings.BASE_DIR) / "static" / "service_worker.js"
    if not path.exists():
        return HttpResponse(
            "console.error('service_worker.js یافت نشد');",
            content_type="application/javascript",
        )
    response = HttpResponse(path.read_text(encoding="utf-8"), content_type="application/javascript")
    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = "no-cache"
    return response


@login_not_required
@require_GET
def health(request):
    """بررسی سلامت برای orchestrator/monitoring.

    حالت پیش‌فرض سبک است: بدون ORM، بدون رندر قالب.
    ?deep=1 اتصال DB را هم می‌سنجد و در خطا 503 برمی‌گرداند.
    عمداً بدون login_required و بدون redirect (URL دقیق «health» ثبت شده است).
    """
    if request.GET.get("deep") in ("1", "true"):
        try:
            connection.ensure_connection()
        except Exception as exc:  # noqa: BLE001 — هر خطای اتصال = ناسالم
            return JsonResponse({"status": "error", "db": str(exc)}, status=503)
        return JsonResponse({"status": "ok", "db": "ok"})
    return JsonResponse({"status": "ok"})


@login_not_required
@require_GET
def language_toggle(request):
    """سوییچ زبان فارسی/انگلیسی — toggle زبان در نوار بالای همهٔ صفحات.

    زبان فعال را بین fa/en برمی‌گرداند و در کوکی استاندارد
    LANGUAGE_COOKIE_NAME ذخیره می‌کند (LocaleMiddleware از همین کوکی
    می‌خواند). بازگشت به همان صفحهٔ قبلی (next یا referer).
    """
    current = (
        translation.get_language()
        or getattr(request, "LANGUAGE_CODE", None)
        or settings.LANGUAGE_CODE
    )
    next_lang = "en" if (current or settings.LANGUAGE_CODE).startswith("fa") else "fa"
    response = redirect("/")
    target = request.GET.get("next") or request.META.get("HTTP_REFERER") or "/"
    if url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        response = redirect(target)
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME,
        next_lang,
        max_age=settings.LANGUAGE_COOKIE_AGE,
        path=settings.LANGUAGE_COOKIE_PATH,
        domain=settings.LANGUAGE_COOKIE_DOMAIN,
        secure=settings.LANGUAGE_COOKIE_SECURE,
        httponly=settings.LANGUAGE_COOKIE_HTTPONLY,
        samesite=settings.LANGUAGE_COOKIE_SAMESITE,
    )
    return response


@login_not_required
def offline(request):
    return render(request, "offline.html")


@login_required
@require_GET
def protected_media(request, path):
    """Serve uploaded files (invoice images) only to authenticated users.

    WhiteNoise serves static files only; without nginx, media must still be
    reachable in production. `django.views.static.serve` handles traversal.
    """
    response = serve(request, path, document_root=settings.MEDIA_ROOT)
    response["Cache-Control"] = "private, max-age=3600"
    return response

