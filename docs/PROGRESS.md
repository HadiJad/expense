# PROGRESS — وضعیت اجرای TASK.md

> هر ادعا باید شاهد واقعی (دستور + خروجی) داشته باشد. آخرین به‌روزرسانی: 2026-12-17.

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
- [x] فاز ۲ — تم/زبان/ساعت/سشن/خروج + تشخیص زبان پیش‌فرض از IP محلی (R-15)
- [~] فاز ۳ — تقویم زبان‌آگاه (جلالی/میلادی) + پیکر ساعت انجام شد؛ پنل ترکیبی date+time باقی مانده
- [x] فاز ۴ — فیلتر ستونی Excel-like سمت سرور روی همهٔ جداول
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

### فاز ۹ — پنج به‌روزرسانی UI/رفتار (۱۴۰۵/۰۹)
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py makemigrations --check --dry-run
No changes detected

$ .venv/bin/python manage.py test --verbosity=1
Ran 32 tests in 9.329s
OK

$ .venv/bin/python manage.py collectstatic --noinput
3 static files copied to staticfiles, 143 post-processed.

$ bash scripts/check_offline_assets.sh
[OK]   No external asset references found.

$ bash -n install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
SCRIPTS_OK
```

سرویس موقت روی پورت 8124 (DEBUG=0، بدون دست‌زدن به سرویس 8002):
```text
/health                                  200
/accounts/login/                         200
/static/js/jalali_picker.js              200
/static/js/table-filters.js              200
/static/css/table-filters.css            200
login POST (admin)                       302
/ /expenses/ /incomes/ /cars/            200
/vehicles/ /invoices/upload/ /settings/  200
```

موارد پیاده‌شده:
- تغییر بازهٔ نوع نگهداری در تنظیمات، برنامه‌های موجود (`interval_days` و `next_due_date`) را هم به‌روز می‌کند.
- صفحهٔ مستقل `/incomes/` + آیتم منو؛ فرم/جدول درآمد از داشبورد حذف شد.
- دکمه‌های «هزینهٔ عمومی»، «هزینهٔ خودرو»، «فاکتور OCR» و «افزودن درآمد» بالای داشبورد.
- ردیف فیلتر ستونی (`f_*`) زیر سرستون جداول هزینه‌ها، خودرو، درآمدها، فاکتورها، تراکنش‌های اخیر و تنظیمات؛
  فرم GET با «فیلتر» و «پاک‌کردن فیلترها»؛ حفظ بازه/دسته/ماه در URL.
- تقویم فارسی جلالی با هفتهٔ شنبه‌محور؛ فرم‌ها/فیلترهای انگلیسی با تقویم میلادی و `type=date`.

### فاز ۱۰ — چیدمان پهن (استفاده از فضای نمایشگر بزرگ)
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py test --verbosity=1
Ran 32 tests in 9.617s
OK

$ .venv/bin/python manage.py collectstatic --noinput
staticfiles updated; 143 post-processed.

$ bash scripts/check_offline_assets.sh
[OK]   No external asset references found.
```

- `--page-max` مشترک برای نوار بالا، پیام‌ها و `.container` با عرض ۱۷۶۰px و padding واکنش‌گرا.
- فرم‌های هزینه/خودرو در دسکتاپ دوستونه (`.form-grid`)، در موبایل تک‌ستونه.
- کارت‌های تنظیمات در نمایشگر بزرگ سه‌ستونه؛ کارت‌های یادآور حداقل ۲۵۰px.
- نمودار داشبورد واکنش‌گرا شد (`viewBox` هم‌عرض کارت) تا متن محورها در عرض زیاد کشیده نشود.
- نسخهٔ asset به `1.2.3` و کش سرویس‌ورکر به `v13` ارتقا یافت؛ فایل‌های فیلتر جدول به precache اضافه شدند.
- فرم درآمد هم با همان چیدمان دوستونه/ساعت گردان فرم هزینه بازنویسی شد.

سرویس موقت روی پورت `8127` (DEBUG=0، بدون دست‌زدن به سرویس 8002):
```text
login (admin)    302
/health / /expenses/ /expenses/add/ /incomes/   200
/cars/ /cars/add/ /vehicles/ /vehicles/add/     200
/invoices/upload/ /settings/                    200
/static/css/styles.css /static/js/dashboard_chart.js 200
```

### فاز ۱۱ — فیلتر خودکار (حذف دکمهٔ فیلتر)
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py test --verbosity=1
Ran 33 tests in 9.405s
OK

$ .venv/bin/python manage.py collectstatic --noinput
2 static files copied; 143 post-processed.

$ bash scripts/check_offline_assets.sh
[OK]   No external asset references found.

$ bash -n install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
SCRIPTS_OK
```

- دکمه‌های «فیلتر» و «اعمال فیلتر» از همهٔ صفحات حذف شدند؛ فقط «پاک‌کردن فیلترها»/× باقی ماند.
- فرم‌های فیلتر GET (ستونی + بازه/دسته/خودرو) با `form.filter-note` / `data-auto-filter`:
  هر فیلدی که مقدار بگیرد فرم را خودکار ارسال می‌کند.
- فیلد متنی با debounce ۶۰۰ms؛ سلکت/تقویم/ساعت با `change` فوری.
- فیلد تاریخ/ساعت فقط وقتی مقدار کامل شد ارسال می‌شود؛ فوکوس و مکان کرسر فیلد متنی
  بعد از ریلود بازگردانده می‌شود تا تایپ قطع نشود.
- ترجمهٔ جدید «فیلترها به‌صورت خودکار اعمال می‌شوند.» + کش سرویس‌ورکر `v14` و نسخه `1.2.4`.

سرویس موقت روی پورت `8128`:
```text
login 302 | / /expenses/ /incomes/ /cars/ /invoices/upload/ /settings/ 200
auto-apply hint on every filter page: yes
submit filter buttons: 0
static/js/table-filters.js: served with AUTO_DELAY/requestSubmit/data-auto-filter
```

### فاز ۱۲ — صفحهٔ ورود کاربرپسند و پیام‌های هم‌زبان
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py test --verbosity=1
Ran 38 tests in 10.535s
OK

$ .venv/bin/python manage.py collectstatic --noinput
4 static files copied; 144 post-processed.

$ bash scripts/check_offline_assets.sh
[OK]   No external asset references found.

$ bash -n install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
SCRIPTS_OK

$ .venv/bin/python manage.py makemigrations --check --dry-run
No changes detected
```

- `core/forms.py` → `LoginForm` با برچسب/placeholder و پیام خطای سادهٔ بومی‌سازی‌شده؛
  در `config/urls.py` پیش از include ثبت شد.
- قالب ورود بازطراحی شد: برند + معرفی، ساعت زنده، آیکون فیلدها، نمایش/پنهان‌کردن
  گذرواژه، هشدار Caps Lock، پیام انقضای نشست (`?timeout=1`) و حفظ `next`.
- همهٔ tooltipها و متن‌های JS از `{% translate %}`/`data-*` می‌آیند: تغییر زبان،
  حالت روشن/تاریک (theme.js هم `title` را هم‌زبان می‌کند) و چشم گذرواژه.
- خطاهای خالی‌بودن فیلد هم با کاتالوگ جنگو هم‌زبان است: «این فیلد لازم است.» / «This field is required.».
- `login.js` جدید + precache در سرویس‌ورکر (`v15`) و نسخهٔ `1.2.5`.

سرویس موقت روی پورت `8129`:
```text
/accounts/login/ (fa)        200  placeholder/راهنماها و tooltipهای فارسی
/accounts/login/ (en cookie) 200  placeholder/راهنماها و tooltipهای انگلیسی
POST ورود نادرست (fa)        200  پیام «نام کاربری یا گذرواژه نادرست است.»
POST ورود درست (admin)       302  سپس / 200
/static/js/login.js          200  شامل data-show-label و getModifierState
/service-worker.js           200  شامل v15 و login.js
```

### فاز ۱۳ — به‌روزرسانی ایمن از GitHub، زبان خودکار بر اساس IP و بازطراحی ورود
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py makemigrations --check --dry-run
No changes detected

$ .venv/bin/python manage.py test --verbosity=1
Ran 47 tests in 13.934s
OK

$ .venv/bin/python manage.py collectstatic --noinput
2 static files copied to 'staticfiles', 142 unmodified, 144 post-processed.

$ bash scripts/check_offline_assets.sh
[OK]   No external asset references found.

$ for f in install.sh start.sh stop.sh restart.sh update.sh uninstall.sh scripts/*.sh; do bash -n "$f"; done
SCRIPTS_OK

$ .venv/bin/python -m py_compile core/geo.py scripts/update_ir_ranges.py
PY_COMPILE_OK

$ .venv/bin/python scripts/update_ir_ranges.py --url file:///tmp/.../delegated-ripencc-latest --output /tmp/opencode/ir_test.txt
[OK] Updated /tmp/opencode/ir_test.txt with 2551 ranges (1972 IPv4, 579 IPv6).
RANGES_MATCH
```

- **به‌روزرسانی ایمن `update.sh`**:
  - بررسی ignore/untracked بودن `.env`، `db.sqlite3` (و `-wal/-shm`)، `media/`،
    `logs/` و `backups/`؛ رد فایل‌های tracked تغییرمحلی‌خورده و branch واگرا.
  - backup آنلاین SQLite + `media/` + `.env` در `backups/YYYYmmdd-HHMMSS/`؛
    هیچ reset/force-push/rebase؛ فقط `git merge --ff-only`.
  - توقف سرویس پیش از migration، نصب offline-first، collectstatic، restart و `/health`.
  - تست واقعی در کپی موقت با remote محلی روی پورت `8130`:
    ```text
    UPDATE_RC=0
    VENV_STILL_PRESENT / REVISION_UPDATED / HEAD_MATCHES_ORIGIN
    ENV_UNCHANGED / MEDIA_UNCHANGED / DB_DATA_PRESERVED
    BACKUP_DB_OK / BACKUP_MEDIA_OK / BACKUP_ENV_OK
    {"status": "ok"} / LOGIN_FA_OK / LOGIN_INTRO_OK / LOGIN_NO_CLOCK_OK / SW_V16_OK
    ```
  - تست رد تغییر محلی tracked: `DIRTY_RC=1`، `DIRTY_REFUSED`، `LOCAL_EDIT_PRESERVED`.
- **زبان خودکار بر اساس IP (R-15)**:
  - `core/geo.py` فهرست محلی `data/ir_ip_ranges.txt` (۲۵۵۱ محدودهٔ IPv4/IPv6) را
    یک‌بار parse و در حافظه cache می‌کند؛ بدون هیچ درخواست شبکه‌ای در مسیر request.
  - `GeoLanguageFallbackMiddleware` فقط بدون کوکی زبان عمل می‌کند، زبان انتخابی را
    در کوکی `django_language` ذخیره می‌کند و هرگز انتخاب صریح کاربر را override نمی‌کند.
  - `TRUST_PROXY=1` برای خواندن اولین IP معتبر `X-Forwarded-For`؛ `GEOIP_MODE=off`
    برای غیرفعال‌سازی؛ نبود/خطای فایل و IP خصوصی/loopback → `fa`.
  - `scripts/update_ir_ranges.py` برای به‌روزرسانی اختیاری/آنلاین فهرست.
  - تست HTTP واقعی روی پورت `8131` با `TRUST_PROXY=1`:
    ```text
    health: {"status": "ok"}
    local_ip: fa
    iran_ip: fa / iran_cookie: fa
    foreign_ip: en / foreign_cookie: en
    explicit_cookie_wins: en
    login.js: 200 / service-worker: v16 / welcome_outside_card: yes
    ```
- **صفحهٔ ورود**: حذف ساعت زنده و اسکریپت‌های clock از صفحهٔ ورود؛ عنوان
  «خوش آمدید» و زیرعنوان به بیرون از کادر ورود (`.auth-intro`) منتقل شدند.
- **سرویس‌ورکر/نسخه**: `APP_VERSION=1.2.6`، `CACHE_VERSION=v16`.
- **smoke test**: `scripts/smoke_test.sh` برای `ALLOWED_HOSTS` پروداکشن
  (`HTTP_HOST=127.0.0.1`) اصلاح شد؛ اجرای موفق روی پورت موقت `8130`:
  ```text
  [OK]   Health endpoint is OK.
  [OK]   Login page is reachable.
  [OK]   Static files are served.
  [OK]   Login flow and dashboard are working.
  [OK]   Smoke test passed.
  ```

### فاز ۱۴ — انتقال متن خوش‌آمدید از صفحهٔ ورود به داشبورد
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py makemigrations --check --dry-run
No changes detected

$ .venv/bin/python manage.py test --verbosity=1
Ran 49 tests in 13.015s
OK

$ .venv/bin/python manage.py collectstatic --noinput
2 static files copied to 'staticfiles', 142 unmodified, 144 post-processed.

$ bash scripts/check_offline_assets.sh
[OK]   No external asset references found.
```

- عنوان «خوش آمدید» (`Welcome back`) و زیرعنوان «برای ثبت هزینه‌ها و درآمدها وارد شوید.»
  (`Sign in to record your expenses and incomes.`) به‌طور کامل از `templates/registration/login.html`
  حذف و به بالای `templates/dashboard/dashboard.html` (`.dashboard-welcome`) منتقل شدند.
- کلاس `.auth-intro` از CSS حذف و استایل `.dashboard-welcome` جایگزین شد.
- تست‌ها: `LoginPageTests` عدم وجود متن خوش‌آمدید در هر دو زبان را بررسی می‌کند و
  `DashboardWelcomeTests` نمایش متن فارسی/انگلیسی در داشبورد را پوشش می‌دهد (مجموع ۴۹ تست).
- نسخهٔ asset به `1.2.7` و کش سرویس‌ورکر به `v17` ارتقا یافت.

### فاز ۱۵ — حذف زیرعنوان، منوی پروفایل در هدر و نام کاربر در خوش‌آمدید
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py makemigrations --check --dry-run
No changes detected

$ .venv/bin/python manage.py test --verbosity=1
Ran 52 tests
OK

$ msgfmt -c -o locale/fa/LC_MESSAGES/django.mo locale/fa/LC_MESSAGES/django.po
MO_OK
```

- زیرعنوان «برای ثبت هزینه‌ها و درآمدها وارد شوید.» از داشبورد حذف شد.
- متن خوش‌آمدید داشبورد با نام کاربر نمایش داده می‌شود: فارسی «نام کاربر، خوش آمدید»
  و انگلیسی `Welcome back, <name>` (نام کامل در صورت وجود، وگرنه نام کاربری).
- آیکن پروفایل در هدر کنار آیکن زبان اضافه شد؛ با کلیک، زیرمنوی کشویی شامل
  نام کاربر و دکمهٔ خروج (POST + CSRF) باز می‌شود. `static/js/profile_menu.js`
  موقعیت منو را با `position: fixed` تنظیم می‌کند تا در نوار افقی بریده نشود و با
  کلیک بیرون / Escape / اسکرول بسته می‌شود.
- کلیدهای ترجمهٔ جدید `Profile` و `Welcome back, %(name)s` به کاتالوگ فارسی اضافه و
  `django.mo` دوباره کامپایل شد.
- نسخهٔ asset به `1.2.8` و کش سرویس‌ورکر به `v18` (با `profile_menu.js` در precache)
  ارتقا یافت.
- تست‌ها: ۵۲ تست شامل بررسی نام کاربر در خوش‌آمدید فارسی/انگلیسی/نام کامل، حذف
  زیرعنوان، جایگاه آیکن پروفایل کنار آیکن زبان، وجود زیرمنو/خروج و برچسب‌های انگلیسی.
- تست HTTP واقعی روی پورت موقت `8133` (با ورود `admin`):
  ```text
  health: {"status": "ok"}
  welcome_with_username: yes / subtitle_removed: yes
  profile_toggle: yes / profile_dropdown: yes / profile_logout: yes / logout_post_action: yes
  profile_menu_js: 200 / service-worker: v18 + profile_menu.js / theme.css profile styles: yes
  ```

### فاز ۱۶ — بازبینی و راستی‌آزمایی زبان خودکار بر اساس IP (R-15)
```text
$ .venv/bin/python manage.py check
System check identified no issues (0 silenced).

$ .venv/bin/python manage.py makemigrations --check --dry-run
No changes detected

$ .venv/bin/python manage.py test --verbosity=1
Ran 53 tests in 15.234s
OK

$ .venv/bin/python manage.py collectstatic --noinput
0 static files copied to 'staticfiles', 145 unmodified, 145 post-processed.

$ bash scripts/check_offline_assets.sh
[OK]   No external asset references found.
```

- پیاده‌سازی R-15 از قبل در `core/geo.py`، `GeoLanguageFallbackMiddleware` و
  `data/ir_ip_ranges.txt` موجود و فعال است؛ در این فاز مسیر واقعی «بار کردن ریشهٔ
  سایت و ریدایرکت به ورود» نیز تست شد (`test_first_visit_to_root_redirects_with_geo_language`).
- تست HTTP واقعی روی پورت موقت `8134` با `TRUST_PROXY=1` (بدون کوکی اولیه):
  ```text
  health: {"status": "ok"}
  iran_ip_login: fa / iran_ip_cookie: fa / iran_ip_lang_header: fa
  foreign_ip_login: en / foreign_ip_cookie: en / foreign_ip_lang_header: en
  iran_ipv6_login: fa / private_local_ip_login: fa / explicit_cookie_wins: en
  ```
- سرویس پروداکشن `8002` فعال و سالم است (`/health` → `{"status":"ok"}`،
  سرویس‌ورکر `v18`) و کد تشخیص IP را دارد؛ برای اعمال آخرین مستندات/تست‌ها
  کافی است `sudo ./update.sh` اجرا شود.

## موانع (Blockers)
- هیچ مانع فعالی نیست.
- فقط نکتهٔ محیطی: PyPI در این محیط در دسترس نبود؛ بستهٔ wheel از کش/پروژه‌های محلی تکمیل شد.

## یادداشت‌ها
- بستهٔ `wheels/` برای CPython 3.14 روی Linux x86_64 کامل است. برای Python/معماری دیگر
  باید با `scripts/build_wheels.sh` یا `pip download --platform ...` بازسازی شود.
- `/service-worker.js` فقط GET را می‌پذیرد؛ HEAD طبق `require_GET` پاسخ 405 می‌دهد (رفتار عمدی).
- باقی‌ماندهٔ نقشهٔ راه: فیلتر ستونی Excel، picker واحد HandyControl-style.
