# راهنمای توسعه‌دهنده (فارسی)

**پروژه:** دستیار حسابداری هزینه (`expense`)
**مخزن:** <https://github.com/HadiJad/expense>
**نسخه:** ۱.۰ — ۱۴۰۵/۰۹/۲۱ (2026-12-12)
**مخاطب:** توسعه‌دهنده‌ای که می‌خواهد پروژه را نصب، گسترش، به‌روزرسانی یا روی سرور اجرا کند.

این فایل مستقل و کامل است. نسخهٔ انگلیسی آن `docs/DEVELOPER_GUIDE.en.md` است و برای کار روی پروژه به آن نیازی ندارید.

---

## ۱) پروژه چیست؟

یک دستیار حسابداری تک‌کاربره با Django 5.2 و SQLite. هزینه‌های عمومی، درآمد، فاکتور با OCR، خودرو و برنامهٔ نگهداری را مدیریت می‌کند و داشبورد دارد. رابط دو‌زبانه (فارسی/انگلیسی)، تقویم شمسی/میلادی، تم روشن/تاریک، ساعت زنده در هدر و پوستهٔ PWA برای مشاهدهٔ آفلاین دارد.

**قابلیت‌های پیاده‌سازی‌شده**

- ورود/خروج با session، محافظت از فایل‌های media و endpoint سلامت `/health`.
- داشبورد با نمودار هزینه/درآمد، یادآورها، تراکنش‌های اخیر و تنظیمات.
- هزینهٔ عمومی و درآمد (ایجاد/ویرایش/حذف)، دسته‌بندی و ورود تاریخ شمسی.
- آپلود فاکتور، OCR اختیاری با Tesseract، بازبینی و تبدیل به هزینه.
- خودرو، هزینهٔ خودرو، نوع و برنامهٔ نگهداری، تنظیمات نمایش در داشبورد.
- تغییر زبان FA/EN، RTL/LTR، اعداد و تقویم بومی.
- تم روشن/تاریک، ساعت زنده در همهٔ صفحات.
- Service Worker/PWA، manifest و صفحهٔ آفلاین.
- خروج خودکار پس از ۱۵ دقیقه بی‌فعالیتی (سمت سرور) و منوی پروفایل در هدر (نام کاربر + خروج).
- اسکریپت‌های عملیاتی: نصب/شروع/توقف/ری‌استارت/به‌روزرسانی/حذف.
- اجرای پروداکشن با gunicorn + WhiteNoise روی پورت **8002**.

**نقشهٔ راه در `TASK.md`**

- فیلتر ستونی شبیه Excel روی همهٔ جداول.
- انتخابگر واحد تاریخ/ساعت/datetime با الهام از HandyControl.
- زبان پیش‌فرض بر اساس IP (ایران → فارسی، خارج → انگلیسی).
- بستهٔ کامل wheel آفلاین برای معماری‌های مختلف و نصب‌کنندهٔ کامل‌تر.
- آزمون‌های پذیرش سرتاسری و انتشار رسمی در GitHub.

`TASK.md` سند پذیرش آن نقشهٔ راه است. این راهنما کد فعلی و روش گسترش ایمن آن را توضیح می‌دهد.

---

## ۲) پیش‌نیازها

| مؤلفه | نیاز |
|---|---|
| Python | ۳.۱۰ تا ۳.۱۳ |
| دیتابیس | SQLite (همراه Python) |
| سیستم‌عامل | Linux (systemd توصیه می‌شود)؛ macOS/Windows برای توسعه |
| پورت | 8002 |
| اختیاری | Tesseract OCR + دادهٔ زبان `fas` برای تشخیص فاکتور |
| اختیاری | `git` و `gh` برای انتشار |

Tesseract بستهٔ pip نیست. در Debian/Ubuntu:

```bash
sudo apt install tesseract-ocr tesseract-ocr-fas
```

بدون آن برنامه اجرا می‌شود؛ فاکتور آپلودشده در وضعیت **در انتظار** می‌ماند.

---

## ۳) شروع سریع (توسعه)

```bash
git clone https://github.com/HadiJad/expense.git
cd expense

python3 -m venv .venv
source .venv/bin/activate          # ویندوز: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# برای توسعه DEBUG=1 را در .env بگذارید (و ALLOWED_HOSTS=* باشد)
# یا قبل از اجرا: export DEBUG=1

python manage.py migrate
python manage.py ensure_admin      # پیش‌فرض: admin / admin+123456
python manage.py runserver 0.0.0.0:8002
```

آدرس <http://127.0.0.1:8002/> و ورود `admin` / `admin+123456`.
اگر `.env.example` را کپی کردید، `DEBUG=0` دارد؛ برای توسعه آن را `1` کنید یا بعد از `collectstatic` از WhiteNoise استفاده کنید. در توسعهٔ عادی `DEBUG=1` بگذارید تا فایل‌های static توسط Django سرو شوند و Service Worker ثبت نشود.

دستورهای پرکاربرد:

```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py test
python manage.py collectstatic --noinput
python manage.py shell
```

---

## ۴) نصب پروداکشن (یک دستور)

```bash
# مسیری را انتخاب کنید که کاربر سرویس به آن دسترسی دارد، مثلا /opt/expense.
sudo mkdir -p /opt && sudo chown "$USER" /opt
git clone https://github.com/HadiJad/expense.git /opt/expense
cd /opt/expense
sudo ./install.sh
```

`install.sh` این مراحل را انجام می‌دهد (خروجی فقط انگلیسی):

۱. نسخهٔ Python (حداقل ۳.۱۰) و معماری را بررسی می‌کند.
۲. `.venv` قبلی را (فقط داخل پروژه) حذف و venv تازه می‌سازد.
۳. `requirements.txt` را اول از `wheels/` محلی و سپس از package index نصب می‌کند.
۴. `.env` با `SECRET_KEY` تصادفی، نام‌های میزبان تشخیص‌داده‌شده و `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` پورت 8002 می‌سازد.
۵. migrate، `collectstatic` و ساخت/به‌روزرسانی کاربر `admin` را اجرا می‌کند.
۶. سرویس `expense.service` (gunicorn روی `0.0.0.0:8002`) را نصب و فعال می‌کند.
۷. در صورت فعال بودن `ufw`/`firewalld` پورت 8002 را باز می‌کند.
۸. منتظر `/health` می‌ماند و URLهای local/LAN و اطلاعات ورود را چاپ می‌کند.

گزینه‌ها:

| گزینه | معنا |
|---|---|
| `--port 8002` | پورت گوش‌دادن (نصب اولیه) |
| `--user NAME` | اجرای سرویس با این کاربر |
| `--no-systemd` | بدون systemd؛ fallback با nohup و cron `@reboot` |
| `--no-firewall` | تغییر ندادن فایروال |
| `--help` | راهنمای انگلیسی |

لاگ‌ها: `logs/install.log`، `logs/access.log`، `logs/error.log`.

### نصب آفلاین

مخزن یک مجموعهٔ کامل wheel برای **CPython 3.14 روی Linux x86_64** دارد (فهرست کامل در `wheels/README.md`). برای هر نسخهٔ Python، سیستم‌عامل یا معماری دیگر، ابتدا مجموعه را بازسازی کنید.

روی ماشینی با اینترنت، wheelهای ماشین هدف را بگیرید:

```bash
bash scripts/build_wheels.sh
# یا دانلود cross-platform طبق بخش ۱۳
```

سپس کل مخزن (همراه `wheels/`) را به سرور آفلاین ببرید و اجرا کنید:

```bash
sudo ./install.sh
```

نصب‌کننده اول `pip install --no-index --find-links wheels ...` را امتحان می‌کند. Tesseract اختیاری است و برای نصب لازم نیست.

### دسترسی LAN

سرویس روی `0.0.0.0:8002` گوش می‌دهد. از دستگاه دیگر در شبکه باز کنید:
`http://<server-lan-ip>:8002/`
اگر نام میزبان در `ALLOWED_HOSTS` نیست، آن را در `.env` اضافه و سرویس را ری‌استارت کنید. این برنامهٔ تک‌کاربره را بدون HTTPS و reverse proxy مستقیماً روی اینترنت باز نکنید.

---

## ۵) عملیات روزمره

```bash
./start.sh                     # شروع و انتظار برای /health
./stop.sh                      # توقف graceful (--force برای SIGKILL)
./restart.sh                   # ری‌استارت و بررسی سلامت
./update.sh                    # backup، دریافت آخرین commit از GitHub، migrate، collectstatic، restart
./uninstall.sh --yes           # حذف برنامه و سرویس
./scripts/smoke_test.sh        # health، صفحهٔ ورود، static و مسیر ورود
```

`update.sh` (در نصب systemd با `sudo`) ابتدا بررسی می‌کند `.env`، `db.sqlite3` (و `-wal/-shm`)، `media/`، `logs/` و `backups/` در git نادیده گرفته شده‌اند و tracked نیستند؛ سپس پوشهٔ `backups/YYYYmmdd-HHMMSS/` را با backup آنلاین SQLite، media و `.env` می‌سازد. اگر فایل tracked تغییر محلی داشته باشد یا branch محلی از `origin` جدا شده باشد متوقف می‌شود و هرگز reset/force-push/rebase نمی‌کند. در نهایت با `git merge --ff-only` به‌روزرسانی می‌کند، وابستگی‌ها را offline-first نصب، سرویس را متوقف، migrate و collectstatic را اجرا، سرویس را راه‌اندازی و `/health` را بررسی می‌کند. پنج backup موفق آخر نگه داشته می‌شود. گزینه‌ها: `--branch`، `--no-backup`، `--no-pull`، `--rebuild-venv`، `--reset-admin`.

`uninstall.sh`:

- سرویس systemd را متوقف/غیرفعال و unit را حذف می‌کند.
- قاعدهٔ فایروال و ورودی cron با مارکر `# expense-autostart` را حذف می‌کند.
- خودش را به `/tmp` کپی و از آنجا اجرا می‌کند، سپس کل پوشهٔ پروژه را حذف می‌کند.
- با `--keep-data` دیتابیس، `media/` و `backups/` را به `/var/backups/expense-<timestamp>/` (یا `$HOME` بدون root) منتقل می‌کند.
- بدون `--yes` برنامهٔ حذف را چاپ و تأیید تایپی `YES` می‌گیرد.

---

## ۶) ساختار مخزن

```text
expense/
├── config/                  تنظیمات، URLها، WSGI
├── core/                    جلالی، geo (IP ایران)، ویجت‌ها، middleware، health،
│                            media محافظت‌شده، template tags
├── data/                    ir_ip_ranges.txt (CIDRهای ایران، آفلاین)
├── expenses/                Category، Expense، Income، Invoice، OCR
├── vehicles/                Vehicle، CarExpense، برنامهٔ نگهداری
├── dashboard/               داشبورد، نمودار، API یادآور، تنظیمات
├── templates/               base.html، ورود، صفحات، partials، admin
├── static/                  css/، js/، icons/، manifest، service_worker
├── locale/fa/               کاتالوگ gettext فارسی (.po/.mo)
├── scripts/                 build_wheels، بررسی آفلاین، smoke test، update_ir_ranges.py، common
├── docs/                    همین راهنما، نسخهٔ انگلیسی، PROGRESS
├── wheels/                  wheelهای آفلاین
├── install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
├── requirements.txt
├── manage.py
├── db.sqlite3               دادهٔ زمان اجرا (git-ignored)
└── media/                   فاکتورهای آپلودی (git-ignored)
```

فایل‌های کلیدی:

| فایل | مسئولیت |
|---|---|
| `config/settings.py` | env، اپ‌ها، middleware، i18n، static/media، امنیت |
| `config/urls.py` | نقشهٔ URL، media محافظت‌شده، health، تغییر زبان |
| `core/middleware.py` | زبان پیش‌فرض، timeout بی‌فعالیتی، Permissions-Policy |
| `core/jalali.py` | بازهٔ ماه شمسی، پارس و قالب‌بندی محلی |
| `core/jalali_utils.py` | ارقام، تبدیل شمسی/میلادی، متن ورودی |
| `core/jalali_form_fields.py` | فیلدها و ویجت‌های تاریخ/ساعت شمسی |
| `core/templatetags/jalali_extras.py` | فیلترهای قالب (`jdate`، `money`، `fa`، ...) |
| `static/js/jalali_picker.js` | انتخابگر تاریخ شمسی/میلادی |
| `static/js/clock_picker.js` | انتخابگر ساعت گردان |
| `static/js/header_clock.js` | ساعت زندهٔ هدر |
| `static/js/theme.js` | تغییر تم روشن/تاریک |
| `static/js/profile_menu.js` | منوی کشویی پروفایل هدر (نام کاربر + خروج) |
| `static/service_worker.js` | کش PWA (با هر دیپلوی `CACHE_VERSION` را بالا ببرید) |

---

## ۷) تنظیمات

تنظیمات از `.env` در ریشهٔ پروژه خوانده می‌شود. loader داخل `config/settings.py` است و به `python-dotenv` نیاز ندارد.

| متغیر | پیش‌فرض | توضیح |
|---|---|---|
| `DEBUG` | `1` | `install.sh` مقدار `0` می‌نویسد |
| `SECRET_KEY` | fallback توسعه | در پروداکشن حتماً تصادفی |
| `ALLOWED_HOSTS` | `*` در DEBUG | با کاما جدا شود |
| `CSRF_TRUSTED_ORIGINS` | خالی | origin کامل، مثل `http://10.0.0.5:8002` |
| `PORT` | `8002` | اسکریپت‌ها و gunicorn |
| `SITE_TIMEZONE` | `Asia/Tehran` | `TIME_ZONE` جنگو |
| `IDLE_TIMEOUT_SECONDS` | `900` | خروج خودکار سمت سرور |
| `HTTPS` | `0` | کوکی امن، HSTS و SSL redirect |
| `TRUST_PROXY` | `0` | در صورت `1` بودن، اولین IP معتبر `X-Forwarded-For` برای تشخیص کشور خوانده می‌شود |
| `GEOIP_MODE` | `local` | `local` = تشخیص با فهرست محلی؛ `off` = همیشه زبان پیش‌فرض |
| `ADMIN_USERNAME` | `admin` | `ensure_admin` |
| `ADMIN_PASSWORD` | `admin+123456` | `ensure_admin` |
| `ADMIN_EMAIL` | `admin@example.com` | `ensure_admin` |

دیتابیس و media داخل پوشهٔ پروژه‌اند. قبل از به‌روزرسانی از هر دو backup بگیرید. دیتابیس تاریخ/ساعت میلادی را ذخیره می‌کند؛ شمسی فقط برای نمایش و ورودی است.

---

## ۸) معماری

### مسیر درخواست

```text
SecurityMiddleware
SessionMiddleware
LocaleMiddleware              -> کوکی django_language
GeoLanguageFallbackMiddleware-> در نبود کوکی: IP ایران/خصوصی fa، خارج en، ذخیره در کوکی
Common / CSRF
AuthenticationMiddleware
LoginRequiredMiddleware
IdleTimeoutMiddleware         -> خروج پس از IDLE_TIMEOUT_SECONDS
Messages / Clickjacking
PermissionsPolicyMiddleware   -> microphone=(self)
```

`IdleTimeoutMiddleware` برای `/api/reminders/` تایمر را تمدید نمی‌کند؛ بنابراین یک تب باز داشبورد باعث زنده‌ماندن بی‌نهایت session نمی‌شود. درخواست AJAX منقضی `401 {"detail": "session_expired"}` می‌گیرد و JS داشبورد به صفحهٔ ورود می‌رود.

### اپ‌ها و مدل داده

| اپ | مدل‌ها |
|---|---|
| `expenses` | `Category`، `Expense`، `Income`، `Invoice`، `InvoiceLine` |
| `vehicles` | `Vehicle`، `CarExpense`، `MaintenanceType`، `MaintenanceSchedule` |
| `dashboard` | `DashboardSetting` |
| `core` | بدون مدل دیتابیس؛ جلالی/i18n/middleware/widget |

`Expense` و `Income` با `-date, -time, -id` مرتب می‌شوند. `CarExpense.save()` برنامهٔ نگهداری را با `vehicles.services.update_schedule_for_expense` به‌روز می‌کند. تبدیل فاکتور idempotent و داخل transaction است.

### نقشهٔ URL

| مسیر | ویو |
|---|---|
| `/` | داشبورد |
| `/expenses/`، `/expenses/add/`، `/expenses/<pk>/edit/`، `/expenses/<pk>/delete/` | هزینه‌ها |
| `/incomes/add/`، `/incomes/<pk>/delete/` | درآمد |
| `/invoices/upload/`، `/invoices/<pk>/review/` | فاکتور/OCR |
| `/cars/...`، `/vehicles/...` | خودرو و هزینهٔ خودرو |
| `/settings/` | تنظیمات داشبورد |
| `/api/reminders/` | تعداد یادآورها به JSON |
| `/accounts/login/`، `/accounts/logout/` | احراز هویت جنگو |
| `/admin/` | پنل ادمین |
| `/health`، `/health/?deep=1` | بررسی سلامت |
| `/i18n/toggle/` | تغییر زبان |
| `/media/<path>` | فایل محافظت‌شده |
| `/service-worker.js` | Service Worker با اسکوپ ریشه |
| `/offline/` | صفحهٔ آفلاین |

---

## ۹) بومی‌سازی و تقویم

### فارسی و انگلیسی

- زبان‌ها: `fa` (RTL) و `en` (LTR).
- متن‌های UI با `{% translate %}` / `gettext`؛ متن JS باید از سرور تزریق شود، نه هاردکد.
- تغییر زبان با `core.views.language_toggle` انجام می‌شود که کوکی `django_language` را عوض و به همان صفحه redirect می‌کند.
- در اولین بازدید (بدون کوکی) زبان از کشور IP انتخاب و در همان کوکی ذخیره می‌شود: IP عمومی ایران یا IP خصوصی/loopback → `fa`؛ IP عمومی خارج ایران → `en`؛ خطا/نبود فایل → `fa`. هیچ درخواست شبکه‌ای در مسیر request زده نمی‌شود؛ `data/ir_ip_ranges.txt` در حافظه cache می‌شود. `TRUST_PROXY=1` اجازهٔ خواندن `X-Forwarded-For` را می‌دهد. انتخاب صریح کاربر (کوکی موجود) همیشه اولویت دارد. فهرست را می‌توان به‌صورت اختیاری/آنلاین با `python3 scripts/update_ir_ranges.py` به‌روز کرد.
- ترجمهٔ فارسی در `locale/fa/LC_MESSAGES/django.po` و `.mo` است. فایل `.mo` کامیت می‌شود تا نصب آفلاین به `gettext` نیاز نداشته باشد.
- افزودن رشته: `{% translate "..." %}` یا `gettext`، افزودن msgid به `.po`، اجرای `python manage.py compilemessages` و کامیت هر دو `.po` و `.mo`. اسکریپت `scripts/build_translations.py` هم برای کاتالوگ سفارشی پروژه موجود است.

### شمسی و میلادی

- دیتابیس تاریخ/ساعت میلادی را ذخیره می‌کند (`USE_TZ=True`، `TIME_ZONE` از `SITE_TIMEZONE`، معمولاً `Asia/Tehran`).
- رابط فارسی مقدار جلالی را از همان تاریخ میلادی مشتق می‌کند.
- `core/jalali.py` بازهٔ ماه و پارس نرم را می‌دهد.
- `core/jalali_utils.py` تبدیل، ارقام فارسی و قالب‌بندی محلی را می‌دهد.
- `core/templatetags/jalali_extras.py` فیلترهای `jdate`، `jtime`، `money`، `fa`، `en` و... را در قالب فراهم می‌کند.
- فیلدهای `core/jalali_form_fields.py` ارقام فارسی و لاتین را می‌پذیرند و `YYYY/MM/DD HH:MM` را parse می‌کنند.

قواعد:

۱. هرگز رشتهٔ شمسی را در دیتابیس ذخیره نکنید.
۲. قالب‌بندی فقط در مرز (قالب، JSON، فرم).
۳. برای فیلتر یک روز شمسی، ابتدا بازهٔ میلادی در `Asia/Tehran` بسازید.
۴. قبل از `int()`/`Decimal()` ارقام فارسی/عربی را نرمال کنید.

### اعداد

- فارسی: `۰۱۲۳۴۵۶۷۸۹`، هزارگان `٬`، اعشار `٫`.
- انگلیسی: `0123456789`، هزارگان `,`، اعشار `.`.
- ورودی باید هر دو مجموعه را بپذیرد؛ خروجی تابع زبان فعال باشد.

---

## ۱۰) سیستم‌های رابط کاربری

### تم

`static/css/theme.css` متغیرهای CSS تم روشن/تاریک را تعریف می‌کند. `static/js/theme.js` مقدار `data-theme` را روی `<html>` عوض می‌کند، انتخاب را در `localStorage` نگه می‌دارد و آیکن را به‌روز می‌کند. اسکریپت inline در `base.html` و `login.html` قبل از CSS تم را اعمال می‌کند تا پرش (FOUC) نباشد.

هنگام افزودن کامپوننت:

- فقط از رنگ‌های `var(--...)` استفاده کنید؛ hex هاردکد ممنوع.
- حالت hover/focus/disabled/selected را در هر دو تم بررسی کنید.
- کنتراست حداقل AA باشد.
- نمودار و picker از همان متغیرها استفاده کنند.

### ساعت هدر

`static/js/header_clock.js` هر ثانیه `#clock-date` و `#clock-time` را به‌روز می‌کند. منطقهٔ زمانی سایت (`Asia/Tehran`) را مبنا می‌گیرد و بر اساس زبان بین شمسی/ارقام فارسی و میلادی/ارقام لاتین جابه‌جا می‌شود. در `base.html`، `login.html`، صفحهٔ آفلاین و override ادمین قرار دارد.

### انتخابگر تاریخ/ساعت

وضعیت فعلی:

- `static/js/jalali_picker.js` + `jalali_picker.css` برای فیلد تاریخ.
- `static/js/clock_picker.js` + `clock_picker.css` برای فیلد ساعت.
- `core/jalali_form_fields.py` کلاس‌ها و data attributeها را رندر می‌کند.
- همهٔ فیلدهای تاریخ/ساعت باید از همین ویجت‌ها استفاده کنند، نه `type="date"` / `type="time"` مرورگر در حالت فارسی.

برنامهٔ آینده (در `TASK.md`): یک کامپوننت با حالت‌های `date`، `time` و `datetime`، پنل ترکیبی، ظاهر الهام‌گرفته از HandyControl و API مبتنی بر `data-picker`.

افزودن فیلد:

```python
from core.jalali_form_fields import JalaliDateField, JalaliTimeField

class MyForm(forms.Form):
    date = JalaliDateField(label=_("Date"))
    time = JalaliTimeField(label=_("Time"), required=False)
```

### جداول و فیلترها

صفحات لیست فعلی فیلترهای سادهٔ GET دارند (ماه/سال، دسته، جستجوی متنی) که در ویوهای همان اپ پیاده شده‌اند. فیلتر ستونی عمومی شبیه Excel هنوز وجود ندارد.

افزودن فیلتر امن:

۱. پارامتر را با `_param_int` یا whitelist بخوانید.
۲. نام فیلد و lookup را اعتبارسنجی کنید؛ هرگز آن را داخل SQL خام نگذارید.
۳. با `QuerySet.filter()`/`Q()` اعمال کنید و پارامترهای pagination را نگه دارید.
۴. برچسب و مقدار را بومی کنید؛ تاریخ شمسی را به بازهٔ میلادی تبدیل کنید.
۵. وضعیت فیلتر را در لینک‌های صفحه‌بندی حفظ کنید.

نقشهٔ راه: فیلتر ستونی سمت سرور با popover، چک‌لیست مقادیر، تعداد، picker تاریخ/ساعت و دکمهٔ پاک‌کردن همه.

### PWA و asset آفلاین

- `static/service_worker.js` از `/service-worker.js` با هدر `Service-Worker-Allowed: /` سرو می‌شود.
- با هر تغییر static، `CACHE_VERSION` را بالا ببرید.
- `/health`، `/api/*` و `/admin/*` هرگز کش نمی‌شوند.
- `static/manifest.json` و آیکن‌ها محلی‌اند؛ CDN ممنوع.
- `scripts/check_offline_assets.sh` در صورت وجود URL خارجی fail می‌کند.
- در توسعه (`DEBUG=1`) سرویس‌ورکر ثبت نمی‌شود تا تغییرات فوری دیده شوند.

---

## ۱۱) احراز هویت، session و خروج

- ورود با `core.forms.LoginForm` (برچسب/راهنما/پیام خطای بومی‌سازی‌شده) روی `/accounts/login/`؛
  قالب شامل برند، نمایش/پنهان‌کردن گذرواژه، هشدار Caps Lock و پیام انقضای نشست است.
  متن خوش‌آمدید در صفحهٔ ورود نمایش داده نمی‌شود؛ در بالای داشبورد
  (`.dashboard-welcome`) به‌صورت «نام کاربر، خوش آمدید» نمایش داده می‌شود و زیرعنوان
  «برای ثبت هزینه‌ها و درآمدها وارد شوید.» حذف شده است.
- خروج **POST** با CSRF از طریق منوی پروفایل در هدر (کنار آیکن زبان)؛ زیرمنو نام
  کاربر (نام کامل یا نام کاربری) و گزینهٔ خروج را نشان می‌دهد و با کلیک بیرون،
  `Escape` یا اسکرول بسته می‌شود.
- `LoginRequiredMiddleware` همهٔ صفحات را محافظت می‌کند. استثناهای عمومی: ورود، health، service worker، صفحهٔ آفلاین و تغییر زبان.
- `IdleTimeoutMiddleware` مقدار `last_activity` را در session نگه می‌دارد و پس از `IDLE_TIMEOUT_SECONDS` (پیش‌فرض ۹۰۰ ثانیه) خارج می‌کند. پولینگ پس‌زمینه تایمر را تمدید نمی‌کند.
- `SESSION_EXPIRE_AT_BROWSER_CLOSE=True`؛ کوکی‌ها `HttpOnly` و `SameSite=Lax`.
- فایل‌های آپلودی فقط برای کاربر واردشده از طریق `core.views.protected_media` سرو می‌شوند.

سیاست رمز، validator حداقل طول جنگو است. رمز پیش‌فرض `admin+123456` برای نصب اولیه است؛ بعد از ورود آن را عوض کنید.

---

## ۱۲) تست

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity=2
python manage.py collectstatic --noinput
bash -n install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
./scripts/check_offline_assets.sh
./scripts/smoke_test.sh
```

تست‌ها در `core/tests.py`، `expenses/tests.py`، `vehicles/tests.py` و `dashboard/tests.py` هستند. برای تغییرات جدید regression test اضافه کنید:

- پارس جلالی، سال کبیسه و مرز منطقهٔ زمانی.
- رفتار timeout (با `override_settings(IDLE_TIMEOUT_SECONDS=1)`).
- تغییر زبان و ارقام بومی.
- اعتبارسنجی فیلتر (نام فیلد نامعتبر باید رد/نادیده شود).
- idempotency تبدیل فاکتور.
- به‌روزرسانی برنامهٔ نگهداری.

برای UI حداقل دستی هر دو زبان و هر دو تم را روی دسکتاپ و موبایل بررسی کنید. اگر Playwright اضافه کردید، آن را اختیاری نگه دارید تا نصب آفلاین به runtime مرورگر نیاز نداشته باشد.

---

## ۱۳) نکات استقرار

### systemd

`install.sh` فایل `/etc/systemd/system/expense.service` را می‌سازد:

```ini
[Service]
User=<app-user>
WorkingDirectory=/path/to/expense
EnvironmentFile=/path/to/expense/.env
ExecStart=/path/to/expense/.venv/bin/gunicorn config.wsgi:application \
  --bind 0.0.0.0:8002 --workers 3 --timeout 120
Restart=always
```

دستورها:

```bash
sudo systemctl status expense
sudo systemctl restart expense
sudo journalctl -u expense -n 100 --no-pager
```

### Reverse proxy / HTTPS

برنامه بدون nginx روی پورت 8002 کار می‌کند. برای VPS عمومی nginx یا Caddy را جلوی آن بگذارید، TLS را terminate کنید و در `.env` مقدار `HTTPS=1` بگذارید (کوکی امن، HSTS، SSL redirect). `CSRF_TRUSTED_ORIGINS` را با origin عمومی تنظیم کنید.

### Backup

```bash
# دستی
cp db.sqlite3 "db.sqlite3.$(date +%Y%m%d-%H%M%S).bak"
tar czf media-$(date +%Y%m%d).tgz media/

# بازگردانی
cp backups/<timestamp>/db.sqlite3 ./db.sqlite3
cp -a backups/<timestamp>/media/. ./media/
```

SQLite برای تک‌کاربره مناسب است. با نوشتن هم‌زمان سنگین، تعداد worker را زیاد نکنید؛ برای چند‌کاربره در تسک جدا به PostgreSQL مهاجرت کنید.

### wheel چندمعماری

`scripts/build_wheels.sh` wheelهای پلتفرم فعلی را می‌گیرد. برای هدف دیگر:

```bash
python3 -m pip download -r requirements.txt -d wheels/aarch64 \
  --only-binary=:all: --platform manylinux2014_aarch64 \
  --python-version 3.12 --implementation cp --abi cp312
```

wheelها را در `wheels/` یا `wheels/<tag>/` بگذارید؛ `install.sh` همهٔ زیرپوشه‌ها را به‌عنوان `--find-links` اضافه می‌کند. نام فایل wheel را هاردکد نکنید.

---

## ۱۴) به‌روزرسانی و انتشار

۱. دریافت کد جدید: `./update.sh` (backup + pull + migrate + restart) یا `git pull --ff-only`.
۲. نصب تغییرات وابستگی: `install.sh` در نصب کامل و `update.sh` با همان منطق offline-first انجام می‌دهد.
۳. اجرای migration: `python manage.py migrate`.
۴. بازسازی static: `python manage.py collectstatic --noinput`.
۵. با هر تغییر static، `APP_VERSION` (در `.env` یا settings) و `CACHE_VERSION` در `static/service_worker.js` را بالا ببرید.
۶. تست‌ها و `scripts/smoke_test.sh` را اجرا کنید.
۷. با Conventional Commits کامیت کنید، tag بزنید (`v1.0.0`) و `main` و tag را push کنید.

`install.sh` فایل `.venv` را از نو می‌سازد؛ `update.sh` آن را نگه می‌دارد. اگر وابستگی یا venv خراب شد، دوباره `sudo ./install.sh` اجرا کنید؛ دیتابیس و media حفظ می‌شوند.

---

## ۱۵) دستورالعمل‌های گسترش

### افزودن صفحه

۱. ویو را در اپ مربوطه (`app/views.py`) بسازید.
۲. URL را در `app/urls.py` اضافه کنید؛ اپ از `config/urls.py` include شود.
۳. قالب را در `templates/<app>/` بسازید.
۴. از `base.html` ارث‌بری کنید؛ فقط در صورت نیاز آیتم منو اضافه کنید.
۵. تست بنویسید و `manage.py check` را اجرا کنید.

### افزودن مدل

۱. در `app/models.py` با `verbose_name`/`verbose_name_plural` ترجمه‌شده با `gettext_lazy` تعریف کنید.
۲. `makemigrations` و `migrate`.
۳. در `app/admin.py` ثبت کنید.
۴. فرم/ویو/قالب و تست اضافه کنید.
۵. قبل از دیپلوی از دیتابیس backup بگیرید.

### افزودن رشتهٔ ترجمه‌شده

۱. `{% translate "English source" %}` یا `gettext("English source")`.
۲. msgid/msgstr فارسی را در `locale/fa/LC_MESSAGES/django.po` اضافه کنید.
۳. کامپایل و کامیت `.po` + `.mo`.
۴. هر دو زبان FA/EN را بررسی کنید؛ متن ترجمه‌نشده نماند.

### افزودن فیلد تاریخ/ساعت

۱. از `JalaliDateField` / `JalaliTimeField` (یا فیلد واحد آینده) استفاده کنید.
۲. فیلد را در قالب فرم رندر کنید.
۳. مطمئن شوید picker با زبان فعال باز و مقدار ISO ذخیره می‌شود.
۴. هنگام فیلتر، بازه را به `Asia/Tehran` تبدیل کنید.

### افزودن فیلتر

۱. پارامتر query و اعتبارسنجی را در ویو اضافه کنید.
۲. آن را به queryset اعمال و فیلترهای قبلی را حفظ کنید.
۳. در لینک‌های pagination/sort نگه دارید.
۴. تست با نام فیلد معتبر و نامعتبر اضافه کنید.

### افزودن API

۱. ویو با `@require_GET`/`@require_POST` و احراز هویت.
۲. خروجی `JsonResponse`؛ برای session منقضی `401`.
۳. در `app/urls.py` ثبت کنید.
۴. endpoint خصوصی را از کش Service Worker خارج نگه دارید.

---

## ۱۶) عیب‌یابی

| نشانه | علت / راه‌حل |
|---|---|
| `DisallowedHost` / HTTP 400 | IP/نام میزبان را در `ALLOWED_HOSTS` `.env` اضافه و restart کنید |
| صفحهٔ ورود بدون CSS | `collectstatic`؛ بررسی `STATIC_ROOT`؛ در DEBUG اپ staticfiles فعال باشد |
| 502 / connection refused | `systemctl status expense`؛ `logs/error.log`؛ پورت 8002 |
| خطای pip در حالت آفلاین | wheel هم‌نسخهٔ Python/OS/arch با `scripts/build_wheels.sh` بسازید |
| OCR فاکتور کار نمی‌کند | Tesseract یا دادهٔ `fas` نیست؛ طبق طراحی «در انتظار» می‌ماند |
| آیکن/فونت آفلاین خراب | URL خارجی وارد شده؛ `scripts/check_offline_assets.sh` |
| خروج زودهنگام session | `IDLE_TIMEOUT_SECONDS`؛ پولینگ پس‌زمینه نباید تمدید کند |
| `CSRF verification failed` | `CSRF_TRUSTED_ORIGINS` با scheme/host/port دقیق |
| تغییر static دیده نمی‌شود | `APP_VERSION`/`CACHE_VERSION` را بالا ببرید؛ کش مرورگر/SW را پاک کنید |
| `ensure_admin` رمز را عوض کرد | در نصب طبیعی است؛ برای فراخوانی دستی `--no-reset` |
| media خطای 404/403 | کاربر باید وارد شده باشد؛ مسیر زیر `/media/` و فایل موجود باشد |

---

## ۱۷) چک‌لیست امنیتی

- [ ] `.env` کامیت نشده و `chmod 600` است.
- [ ] در پروداکشن `DEBUG=0`.
- [ ] `SECRET_KEY` تصادفی و یکتا.
- [ ] `ALLOWED_HOSTS` مشخص (روی سرور عمومی از `*` پرهیز کنید).
- [ ] `CSRF_TRUSTED_ORIGINS` با origin واقعی.
- [ ] HTTPS فعال (`HTTPS=1`) پشت پروکسی TLS.
- [ ] media نیازمند احراز هویت.
- [ ] خروج POST + CSRF.
- [ ] backup خارج از مخزن و تست‌شده.
- [ ] رمز پیش‌فرض ادمین بعد از اولین ورود عوض شده.

---

## ۱۸) نقشهٔ راه و منبع حقیقت

`TASK.md` مشخصات کامل پذیرش را دارد: ۲۳ نیازمندی شماره‌دار، فازهای اجرا، چک‌لیست پذیرش و جریان انتشار. قبل از تغییرات بزرگ آن را بخوانید. `docs/PROGRESS.md` چک‌لیست زنده و دفتر شواهد است.

اگر تغییری با `TASK.md` تعارض داشت، توقف کنید و تعارض را صریح حل کنید؛ هیچ الزامی را بی‌صدا حذف نکنید.

---

## ۱۹) قواعد مشارکت

- تغییرات با ساختار و نام‌گذاری فعلی پروژه هم‌خوان باشد.
- commitهای کوچک و متمرکز (`feat:`، `fix:`، `docs:`، `test:`، `chore:`).
- هرگز force-push یا بازنویسی تاریخچهٔ مشترک نکنید.
- `.env`، `db.sqlite3`، `media/`، `logs/`، `backups/` و `.venv/` را کامیت نکنید.
- CDN یا فونت/آیکن خارجی اضافه نکنید.
- هنگام تغییر UI، هر دو زبان و هر دو تم را تست کنید.
- با تغییر رفتار، این راهنما و نسخهٔ انگلیسی را به‌روز کنید.

