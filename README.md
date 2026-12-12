# دستیار حساب‌داری (Expense Accounting Assistant)

مدیریت هزینه‌های عمومی و خودرو، درآمد، فاکتور با OCR، تقویم شمسی، رابط دو‌زبانه،
تم روشن/تاریک و PWA. اجرای پروداکشن روی پورت **8002**.

## نصب سریع روی سرور (clone + install)

```bash
git clone https://github.com/HadiJad/expense.git
cd expense
sudo ./install.sh
```

اسکریپت نصب venv را از نو می‌سازد، وابستگی‌ها را اول از `wheels/` (آفلاین) و سپس
از package index نصب می‌کند، migration و collectstatic را اجرا می‌کند، کاربر
`admin / admin+123456` را می‌سازد و سرویس `expense.service` را روی
`0.0.0.0:8002` فعال می‌کند. خروجی نصب فقط انگلیسی است.

```bash
./start.sh | ./stop.sh | ./restart.sh | ./update.sh
sudo ./uninstall.sh --yes
```

## مستندات توسعه‌دهنده

- فارسی: [`docs/DEVELOPER_GUIDE.fa.md`](docs/DEVELOPER_GUIDE.fa.md)
- English: [`docs/DEVELOPER_GUIDE.en.md`](docs/DEVELOPER_GUIDE.en.md)
- مشخصات کامل و نقشهٔ راه: [`TASK.md`](TASK.md)
- وضعیت اجرا: [`docs/PROGRESS.md`](docs/PROGRESS.md)

## نصب دستی (توسعه)

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # برای توسعه DEBUG=1
python manage.py migrate
python manage.py ensure_admin
python manage.py runserver 0.0.0.0:8002   # ورود: admin / admin+123456
```

## بروزرسانی‌های نسخهٔ 1.2.0

1. **ساعت و تاریخ زنده** — در نوار بالای همهٔ صفحات (حتی صفحهٔ ورود) با به‌روزرسانی هر ثانیه؛
   فارسی: تاریخ شمسی + ارقام فارسی، انگلیسی: تاریخ میلادی + ارقام لاتین.
2. **Toggle زبان (فارسی/انگلیسی)** — کنار toggle حالت روشن/تاریک در نوار بالا و صفحهٔ ورود؛
   با تغییر زبان، کل اجزای برنامه (منوها، فرم‌ها، جداول، پیام‌ها، پیغام‌های خطا،
   برچسب نمودار و تقویم) ترجمه می‌شود و جهت صفحات rtl/ltr عوض می‌شود.
   تاریخ‌ها در انگلیسی میلادی و ارقام لاتین نمایش داده می‌شوند.
3. **ساعت گردان دایره‌ای** — همهٔ فیلدهای ساعت با ویجت گردان جدید (مطابق اسکرین‌شات مرجع:
   برچسب بالا، صفحهٔ تیک‌دار، عقربهٔ قابل‌کشیدن با نشانگر فیروزه‌ای، دکمهٔ سبز تأیید و «الان»)
   پر می‌شوند؛ پیکر قدیمی ساعت از کل پروژه حذف شد.
4. **منوی فشردهٔ جدید** — نوار بالای تک‌ردیفی با آیکون و برچسب کوتاه؛ در موبایل فقط آیکون‌ها؛
   فضای بسیار کمتری نسبت به قبل می‌گیرد.
5. **نمودار هزینه/درآمد داشبورد** — نمودار میله‌ای SVG خالص (بدون وابستگی خارجی، آفلاین)
   روزانهٔ هزینه‌ها (عمومی + خودرو) و درآمد به‌تفکیک روزِ ماه، با ناوبری ماه قبل/بعد،
   کارت‌های هزینه/درآمد/مانده و فرم ثبت درآمد + جدول درآمدها.
6. **ورود صوتی فرم هزینه** — تیک «ورود صوتی» → سوال تأیید → جملهٔ الگو → ضبط با میکروفون
   (Web Speech API، fa-IR) یا تایپ جمله؛ پارس خودکار «در تاریخ … ساعت … دسته … شرح سند …
   تعداد … قیمت واحد … یادداشت …» و پرشدن فیلدها؛ اگر دسته گفته‌شده در لیست نبود
   پیغام «دسته باید از لیست دسته انتخاب شود» قبل از تأیید؛ ذخیره فقط پس از تأیید کاربر.

نکته: مایگریشن جدید (Income + نام‌های ترجمه‌پذیر) اضافه شده — پس از دیپلوی
`python manage.py migrate` را اجرا کنید.

## معماری
- `config/` — تنظیمات و ریشهٔ URLها (Django 5.x)
- `core/` — کیت جلالی (`core/jalali.py`)، فیلترهای قالب (`core/templatetags/jalali_extras.py`)، سرویس‌ورکر و صفحهٔ آفلاین
- `expenses/` — دسته، هزینه، درآمد، فاکتور (ImageField) + OCR و تبدیل به هزینه
- `vehicles/` — وسیلهٔ نقلیه، هزینهٔ خودرو، نوع و برنامهٔ نگهداری (به‌روزرسانی خودکار با هر ثبت هزینهٔ خودرو)
- `dashboard/` — کارت‌های یادآور، نمودار هزینه/درآمد، مجموع ماه جاری، آخرین تراکنش‌ها، API یادآور و صفحهٔ تنظیمات
- `templates/` — قالب‌های دو-زبانه (fa/en) با {% translate %}
- `static/` — CSS، JS (تقویم شمسی، ساعت گردان، نمودار، ورود صوتی، ساعت هدر)، `manifest.json`، `service_worker.js` و آیکون‌ها
- `locale/fa/LC_MESSAGES/` — ترجمهٔ فارسی (django.po/mo) — بازتولید با `python3 scripts/build_translations.py`
- `scripts/seed_demo.py` — دادهٔ نمونه (ادمین `admin` / `admin+123456`، دسته‌ها، انواع نگهداری، وسایل و هزینه‌ها)

## راه‌اندازی
```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt        # نصب آنلاین
# یا نصب آفلاین:
#   pip download -r requirements.txt -d wheels   (یک‌بار، آفلاین‌پذیر)
#   pip install --no-index --find-links=wheels -r requirements.txt

python manage.py migrate
python manage.py shell --no-startup -c "exec(open('scripts/seed_demo.py', encoding='utf-8').read())"
python manage.py runserver 0.0.0.0:8002   # ورود: admin / admin+123456
```

سطح سیستم (برای OCR): `sudo apt install tesseract-ocr tesseract-ocr-fas`
اگر Tesseract نباشد، فاکتور با وضعیت «در انتظار» ذخیره می‌شود تا دستی کامل شود.

## تست
```bash
python manage.py test
```

## آفلاین (PWA)
- اسکوپ ریشه: `/service-worker.js` با هدر `Service-Worker-Allowed: /`
- استراتژی: HTML/JS/CSS خودِ پروژه **شبکه-اول** با fallback کش (آپدیت‌ها در همان
  ریلود عادی می‌رسند)؛ فقط assetهای با نام هش‌دار cache-first مجازند؛
  `/health` و `/api/*` و `/admin/*` هرگز کش نمی‌شوند.
- `manifest.json`: RTL فارسی، نصب‌پذیر (فقط HTTPS/localhost)

### نسخه‌گذاری کش (اجباری در دیپلوی)
- `static/service_worker.js` → ثابت `CACHE_VERSION` (فعلاً `v10`):
  **با هر دیپلوی که فایل‌های static تغییر می‌کنند یک واحد زیاد کنید.**
- `config/settings.py` → `APP_VERSION` برای cache-busting لینک‌های قالب
  (`?v={{ APP_VERSION }}`). در پروداکشن به‌جای آن `ManifestStaticFilesStorage`
  توصیه می‌شود (نام فایل هش‌دار → cache-first امن).

### حالت توسعه (DEBUG=True)
- سرویس‌ورکر **ثبت نمی‌شود** (کد ثبت داخل `{% if not debug %}` در `base.html`).
- kill-switch در پروداکشن: اجرای `localStorage.setItem("SETTINGS_SW_DISABLED","1")`
  در کنسول و ریلود — ثبت SW کاملاً متوقف می‌شود.

### پاک‌سازی دستی کش سرویس‌ورکر (اگر ناچار شدید)
1. DevTools → تب **Application** → **Service Workers**
2. روی SW فعلی: **Unregister** (تیک «Update on reload» هم مفید است)
3. همان‌جا → **Storage** → **Clear site data**
4. ریلود سخت: `Ctrl+Shift+R`
(با رعایت قرارداد `CACHE_VERSION` این کار لازم نمی‌شود — یک ریلود عادی کافی است.)

## بررسی سلامت
- `GET /health` → `200 {"status":"ok"}` — سبک؛ بدون ORM، بدون auth، بدون redirect.
- `GET /health?deep=1` → اتصال DB را هم می‌سنجد؛ در خطا `503`.
- برای Docker/کوبرنتیز: `HEALTHCHECK`/`livenessProbe` را روی `/health` تنظیم کنید.


## نکات محیطی این مخزن
- در این محیط شبکهٔ pip در دسترس نبود؛ Django 5.2.19، jdatetime 6.1.1، sqlparse، asgiref، whitenoise و Pillow 12 از وینهایت‌های محلی (`/home/itman/django`، وین‌انوهای پروژه‌های دیگر) داخل `.venv` کپی شد.
- با نصب آنلاین، `pip install -r requirements.txt` پین‌های رسمی (Django 5.1.4 و …) را جایگزین می‌کند.

## میکروفون (ورود صوتی) — شرط فعال‌سازی و رفع بلاک کروم
Web Speech API مرورگر فقط در «زمینهٔ امن» کار می‌کند:
- ✅ `https://…` (با گواهی معتبر) یا `http://localhost…` / `127.0.0.1`
- ❌ `http://<server-ip>` (IP خام بدون HTTPS) — کروم درخواست میکروفون را
  حتی بدون پرسیدن از کاربر رد می‌کند.

اگر با کلیک روی «شروع ضبط» پیغام «دسترسی به میکروفون داده نشد» دیدید:
1. **در نوار آدرس کروم** روی آیکن کنار نشانی سایت کلیک کنید → «تنظیمات سایت» →
   «میکروفون» → «اجازه». سپس صفحه را دوباره بارگذاری کنید (F5).
2. یا `chrome://settings/content/microphone` را باز کنید:
   - کلید «سایت‌ها می‌توانند برای استفاده از میکروفون درخواست کنند» روشن باشد؛
   - نشانی سایت از فهرست «مجاز نیست» حذف یا به فهرست «مجاز» اضافه شود.
3. **برای کارکرد واقعی روی سرور، سایت باید HTTPS داشته باشد** — مثلاً با
   nginx + certbot (Let's Encrypt) یا هر پروکسی TLS دیگری. پس از HTTPS شدن،
   کروم اجازهٔ میکروفون را در همان بار اول می‌پرسد.
- خودِ برنامه حالا وضعیت میکروفون را تشخیص می‌دهد: اگر دسترسی بلاک باشد یا
  صفحه با http باز شده باشد، راهنمای قدم‌به‌قدم + دکمهٔ «تلاش دوباره» در همان
  پنل «ورود صوتی» نمایش داده می‌شود.
- سرصفحهٔ `Permissions-Policy: microphone=(self)` هم توسط میان‌افزار
  `core.middleware.PermissionsPolicyMiddleware` ارسال می‌شود.
