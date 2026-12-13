# PROGRESS — وضعیت اجرای TASK.md

> هر ادعا باید شاهد واقعی (دستور + خروجی) داشته باشد. آخرین به‌روزرسانی: 2026-12-13.

## Baseline (فاز ۰)
- تاریخ: 2026-12-12
- نسخهٔ Python / Django: Python 3.14.4 / Django 5.2.19
- وضعیت `manage.py check`: بدون خطا (0 silenced)
- وضعیت `manage.py test`: ۲۱ تست قبل از تغییرات، ۲۳ تست بعد از افزودن تست‌های timeout
- شکاف‌های شناسایی‌شده:
  - نبود اسکریپت نصب/سرویس واقعی و `.env`
  - `requirements.txt` نامعتبر (شامل بستهٔ سیستمی tesseract)
  - رمز ادمین ناسازگار (`admin123` در README/seed در برابر `admin+123456`)
  - نبود timeout بی‌فعالیتی، media محافظت‌نشده
  - فیلتر ستونی Excel، picker واحد و زبان پیش‌فرض IP پیاده نشده بود

## چک‌لیست فازها
- [x] فاز ۰ — Audit
- [x] فاز ۱ — Config و Production (`.env`، WhiteNoise، gunicorn، media محافظت‌شده)
- [~] فاز ۲ — تم/زبان/ساعت/سشن/خروج انجام شد؛ GeoIP پیش‌فرض باقی مانده
- [ ] فاز ۳ — DateTimePicker واحد
- [ ] فاز ۴ — فیلتر جداول
- [x] فاز ۵ — آفلاین/Asset (بررسی asset خارجی + بستهٔ کامل wheel)
- [x] فاز ۶ — اسکریپت‌ها/سرویس/نصب
- [x] فاز ۷ — تست/مستندات (راهنمای FA/EN، ۲۳ تست، smoke)
- [x] فاز ۸ — GitHub (مخزن عمومی، tagها، clone عمومی)

## شواهد

### فاز ۱ و ۷ — check / test / static
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py test
Ran 23 tests in 5.830s
OK

$ .venv/bin/python manage.py collectstatic --noinput
127 static files copied ... 141 post-processed.

$ ./scripts/check_offline_assets.sh
[OK]   No external asset references found.
```

### فاز ۶ — سینتکس اسکریپت‌ها
```text
$ for f in install.sh start.sh stop.sh restart.sh update.sh uninstall.sh scripts/*.sh; do bash -n "$f"; done
(no output = OK)
```

### Production mode — gunicorn + WhiteNoise (DEBUG=0)
```text
/health                      200  {"status": "ok"}
/accounts/login/             200
/static/css/styles.css       200
/service-worker.js           200  Content-Type: application/javascript
                                  Service-Worker-Allowed: /
/media/test.txt              302  (login required)
```

### نصب آفلاین — venv تازه بدون شبکه
```text
$ pip install --no-index --find-links wheels -r requirements.txt
Successfully installed Django-5.2.19 Pillow-11.3.0 asgiref-3.13.0 \
  gunicorn-23.0.0 jalali-core-1.0.0 jdatetime-6.1.1 packaging-26.3 \
  pytesseract-0.3.13 sqlparse-0.6.1 whitenoise-6.12.0
```

### فاز ۸ — کلون عمومی و اجرای سرتاسری روی پورت مجزا (8123)
```text
$ git clone --depth 1 https://github.com/HadiJad/expense.git /tmp/expense-e2e
$ readlink /proc/<gunicorn>/cwd
/tmp/expense-e2e

health:        {"status": "ok"}
login page:    200
static css:    200
login POST:    302
dashboard:     200
gunicorn errors: none
```

### فاز ۸ — GitHub
```text
repo:    https://github.com/HadiJad/expense (public)
branch:  main @ 2bb64f6
tags:    v1.0.0, v1.0.1, v1.0.2, v1.0.3, v1.0.4
```

## موانع (Blockers)
- هیچ مانع فعالی نیست.
- فقط نکتهٔ محیطی: PyPI در این محیط در دسترس نبود؛ بستهٔ wheel از کش/پروژه‌های محلی تکمیل شد.

## یادداشت‌ها
- بستهٔ `wheels/` برای CPython 3.14 روی Linux x86_64 کامل است. برای Python/معماری دیگر
  باید با `scripts/build_wheels.sh` یا `pip download --platform ...` بازسازی شود.
- `/service-worker.js` فقط GET را می‌پذیرد؛ HEAD طبق `require_GET` پاسخ 405 می‌دهد (رفتار عمدی).
- باقی‌ماندهٔ نقشهٔ راه: فیلتر ستونی Excel، picker واحد HandyControl-style،
  زبان پیش‌فرض بر اساس IP.
