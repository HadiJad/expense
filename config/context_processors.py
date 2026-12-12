"""پردازنده‌های کانتکست سراسری قالب‌ها."""
from django.conf import settings
from django.utils.translation import get_language


def app_version(request):
    """نسخهٔ برنامه + وضعیت سرویس‌ورکر + زبان فعال برای قالب‌ها.

    - {{ APP_VERSION }}: پارامتر ?v= برای لینک‌های CSS/JS (cache-busting).
    - {{ SW_ENABLED }}: فقط در غیر-DEBUG سرویس‌ورکر ثبت شود؛ توسعهٔ محلی
      هرگز با کش نجنگد. (پروسسور استاندارد debug جنگو فقط برای
      INTERNAL_IPS مقدار می‌دهد و به‌تنهایی اتکاپذیر نیست.)
    - {{ LANG }} / {{ DIR }}: زبان فعال (fa/en) و جهت متن (rtl/ltr)
      برای toggle زبان و چینش صفحات انگلیسی.
    """
    lang = get_language() or "fa"
    return {
        "APP_VERSION": getattr(settings, "APP_VERSION", "0"),
        "SW_ENABLED": not settings.DEBUG,
        "LANG": lang,
        "DIR": "ltr" if lang.startswith("en") else "rtl",
    }
