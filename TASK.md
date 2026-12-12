# TASK.md — سند مرجع پروژهٔ «دستیار حسابداری» (expense)

> **نسخه:** 1.0.0
> **تاریخ:** 2026-12-12
> **مخاطب:** AI Agent CLI (Claude Code / Codex / Cursor / هر Agent مشابه)
> **وضعیت:** این فایل «تنها منبع حقیقت» پروژه است. هر تصمیم، الزام و معیار پذیرش باید از همین فایل استخراج شود.

---

## 0) دستور اجرا برای Agent (اول این را بخوان)

1. قبل از هر تغییری، این فایل را **کامل** بخوان؛ سپس `AGENTS.md` را.
2. ابتدا یک بازبینی (Audit) از وضعیت فعلی انجام بده و خروجی را در `docs/PROGRESS.md` ثبت کن.
3. کار را **فازبه‌فاز** (بخش ۶) انجام بده. بعد از هر فاز:
   - تست‌های مربوطه را اجرا کن،
   - خروجی واقعی تست‌ها را در `docs/PROGRESS.md` ذخیره کن،
   - یک commit مستقل با پیام Conventional Commits بزن.
4. هیچ فازی را «تمام‌شده» اعلام نکن مگر معیارهای پذیرش همان فاز (بخش ۷) با شواهد اجرا شده باشد.
5. اگر به مانع بیرونی (نبود `gh`، نبود دسترسی شبکه، نبود اعتبارنامه) خوردی: **توقف کن، دقیقاً همان مانع و دستور رفعش را گزارش بده**؛ وانمود نکن که انجام شده است.
6. سؤال فقط وقتی بپرس که تصمیم در این سند نباشد یا دو الزام واقعاً با هم تعارض داشته باشند. تصمیم‌های قطعی در بخش ۲ آمده‌اند.
7. در پایان، گزارش نهایی را طبق قالب بخش ۹ (فارسی) ارائه بده.

**پرامپت پیشنهادی به CLI:**

```text
TASK.md و AGENTS.md را کامل بخوان. TASK.md تنها منبع حقیقت است.
طبق فازهای بخش ۶ جلو برو، بعد از هر فاز تست کن و در docs/PROGRESS.md شاهد ثبت کن.
تا وقتی همهٔ معیارهای پذیرش بخش ۷ با شواهد پاس نشده‌اند، «تمام شد» اعلام نکن.
در پایان گزارش فارسی بخش ۹ را بده.
```

---

## 1) هدف پروژه

پروژهٔ فعلی یک «دستیار حسابداری» جنگو (Django) برای مدیریت هزینه‌های عمومی و خودرو، فاکتور با OCR، داشبورد، PWA و رابط فارسی است. هدف این تسک تبدیل آن به یک محصول **آمادهٔ تحویل** است:

- اجرای پایدار روی **VPS** و هم‌زمان روی **شبکهٔ محلی (LAN)** روی پورت **8002**
- نصب و اجرای **کاملاً آفلاین** (بدون اینترنت) روی شبکهٔ محلی
- مجموعهٔ کامل اسکریپت‌های عملیاتی و سرویس auto-start
- رابط کاملاً دو‌زبانه (فارسی/انگلیسی)، تقویم شمسی/میلادی، اعداد بومی، تم روشن/تاریک
- انتخابگر تاریخ/ساعت الهام‌گرفته از HandyControl DateTimePicker (ترکیبی و جدا)
- فیلتر ستونی شبیه Excel روی همهٔ جداول
- ورود/خروج امن با timeout عدم فعالیت ۱۵ دقیقه
- انتشار بدون خطا در GitHub روی `HadiJad/expense`

**وضعیت فعلی که باید حفظ شود و از آن عبور نکنیم:** OCR فاکتور، مدیریت خودرو و نگهداری، نمودار داشبورد، ورود صوتی، PWA/Service Worker، `/health`، تقویم جلالی، تم و ترجمهٔ موجود. این‌ها نباید رگرسیون کنند.

---

## 2) تصمیم‌های قطعی (بدون نیاز به پرسش)

| کلید | مقدار قطعی |
|---|---|
| نام پروژه | `expense` |
| پورت | **8002** (همه‌جا: gunicorn، `.env`، لینک‌ها، فایروال، مستندات) |
| نام سرویس systemd | `expense.service` |
| مخزن GitHub | `HadiJad/expense` |
| شاخهٔ اصلی | `main` |
| visibility مخزن | `private` به‌صورت پیش‌فرض؛ قابل تغییر با `REPO_VISIBILITY` |
| یوزر ادمین | `admin` |
| پسورد ادمین | `admin+123456` (دقیقاً همین) |
| منطقهٔ زمانی سایت | `Asia/Tehran` |
| ساعت | ۲۴ ساعته در هر دو زبان (`HH:MM:SS`) |
| تقویم فارسی | جلالی، هفته از **شنبه** |
| تقویم انگلیسی | میلادی (Gregorian)، هفته از **دوشنبه** |
| اعداد فارسی | `۰۱۲۳۴۵۶۷۸۹`، جداکنندهٔ هزارگان `٬`، اعشار `٫` |
| اعداد انگلیسی | `0123456789`، هزارگان `,`، اعشار `.` |
| زبان پیش‌فرض | بر اساس IP اولین بازدید؛ سپس انتخاب صریح کاربر |
| خروجی کنسول اسکریپت‌ها | **فقط انگلیسی و ASCII-safe** (فارسی ممنوع) |
| دیتابیس | SQLite فعلی (تک‌کاربره)؛ مسیر `db.sqlite3` در ریشهٔ پروژه |
| Python | حداقل 3.10؛ پشتیبانی هدف 3.10 تا 3.13 |
| وب‌سرور پروداکشن | gunicorn + whitenoise (بدون نیاز به nginx) |
| مسیر نصب | همان پوشه‌ای که `install.sh` در آن است (`APP_DIR`)؛ بدون مسیر هاردکد |
| backup قبل از update | `backups/YYYYmmdd-HHMMSS/` با نگهداری ۵ نسخهٔ آخر |

> **نکته:** README و `scripts/seed_demo.py` قبلاً از `admin/admin123` استفاده می‌کردند؛ اصلاح شدند. منبع حقیقت `admin+123456` است.

---

## 3) قواعد غیرقابل‌مذاکره (Guardrails)

1. **بدون CDN و بدون منبع خارجی:** هیچ فونت، آیکون، CSS، JS یا تصویری از `http(s)://` خارج از دامنهٔ خود پروژه بارگذاری نشود. همهٔ assetها محلی و در `static/` باشند. (استثنای مجاز فقط namespaceهای XML مثل `http://www.w3.org/2000/svg` است که درخواست شبکه نیست.)
2. **بدون راز هاردکد:** `SECRET_KEY`، پسورد، `DEBUG` و `ALLOWED_HOSTS` از `.env` خوانده شوند. `.env` هرگز commit نشود.
3. **بدون حذف داده بدون backup:** هیچ اسکریپت/مهاجرتی نباید `db.sqlite3` یا `media/` را بدون نسخهٔ پشتیبان حذف کند.
4. **همهٔ رشته‌های UI ترجمه‌شده:** هیچ متن فارسی/انگلیسی هاردکد در قالب، Python یا JS نماند. متن‌ها با `gettext`/`{% translate %}` یا دیکشنری i18n سمت JS.
5. **اسکریپت‌ها انگلیسی:** تمام `echo`ها، خطاها، `--help` و لاگ‌های نصب/آپدیت/حذف انگلیسی و ASCII باشند. (فقط رابط وب فارسی می‌شود.)
6. **بدون رگرسیون:** قابلیت‌های موجود (OCR، خودرو، نمودار، ورود صوتی، PWA، health) باید بعد از تغییرات کار کنند.
7. **تست قبل از اعلام پایان:** هیچ ادعای «انجام شد» بدون اجرای واقعی و ثبت خروجی در `docs/PROGRESS.md` پذیرفته نیست.
8. **بدون force-push:** هرگز `git push --force` یا بازنویسی تاریخچه نداشته باش.
9. **دسترس‌پذیری:** کنتراست AA، فوکوس قابل‌مشاهده، `aria-label` ترجمه‌شده، ناوبری با کیبورد، هدف لمسی ≥ 44px.
10. **بدون `alert()`/`confirm()` مرورگر:** پیام‌ها و تأییدها با modal سفارشی، ترجمه‌شده و هماهنگ با تم.
11. **بدون کتابخانهٔ خارجی برای picker:** پیاده‌سازی vanilla JS/CSS، بدون jQuery/Flatpickr/CDN.
12. **سازگاری معماری:** هیچ فرض `x86_64` در اسکریپت‌ها نباشد؛ انتخاب wheel با pip و tagهای خودش انجام شود.
13. **همهٔ مسیرها quote شوند:** `"$APP_DIR"` و الگوهای `set -Eeuo pipefail`؛ حذف‌های خطرناک با بررسی مسیر.
14. **اعتبارسنجی ورودی فیلترها:** نام فیلدها whitelist شوند؛ بدون `raw SQL` و بدون `eval`.

---

## 4) نیازمندی‌ها با شناسه (Requirement IDs)

### R-01 — اجرا روی پورت 8002 (VPS + LAN)
- gunicorn روی `0.0.0.0:8002` گوش دهد؛ `runserver` توسعه هم `0.0.0.0:8002`.
- `ALLOWED_HOSTS` شامل `localhost`، `127.0.0.1`، hostname سرور و IPهای فعلی سرور/LAN باشد؛ از `.env` قابل افزودن.
- `CSRF_TRUSTED_ORIGINS` برای `http://<ip>:8002` و در صورت HTTPS برای دامنه تنظیم شود.
- در پایان نصب، URLهای قابل استفاده (localhost، IP سرور، IP LAN) با متن انگلیسی چاپ شوند.
- **پذیرش:** `curl -fsS http://127.0.0.1:8002/health` مقدار `{"status":"ok"}` بدهد و از یک دستگاه دیگر در LAN هم صفحهٔ ورود باز شود.

### R-02 — اجرای هم‌زمان روی VPS و شبکهٔ محلی
- سرویس به `0.0.0.0` bind شود (نه `127.0.0.1`).
- `install.sh` در صورت فعال بودن `ufw` یا `firewalld` پورت 8002 را باز کند و در لاگ انگلیسی ثبت کند؛ در `uninstall.sh` همان قاعده حذف شود.
- اگر پشت nginx قرار گرفت، نمونهٔ config در `deploy/nginx.conf.example` باشد (اجباری نیست).
- **پذیرش:** از دستگاه دوم در همان LAN، `http://<LAN-IP>:8002/` باز شود؛ روی VPS هم از اینترنت (در صورت باز بودن فایروال) باز شود.

### R-03 — نصب و اجرای آفلاین
- `install.sh` اول از همه **بدون اینترنت** تلاش کند: `pip install --no-index --find-links wheels/... -r requirements.txt`.
- اگر wheel مناسب موجود نبود، فقط در صورت وجود اینترنت به mirror/PyPI fallback کند؛ در غیر این صورت خطای انگلیسی واضح با دستور ساخت wheel برای همان معماری بدهد.
- هیچ مرحلهٔ نصب نباید به `apt` یا دانلود اینترنتی **الزامی** وابسته باشد. Tesseract/OCR اختیاری است؛ نبودش نباید نصب را fail کند (فاکتور در وضعیت «در انتظار» بماند و پیام ترجمه‌شده نمایش داده شود).
- `requirements.txt` نباید شامل بسته‌های غیر pip مثل `tesseract-ocr` باشد (این‌ها الان باعث خطای نصب می‌شوند و باید حذف شوند).
- برای محیط‌هایی که `python3 -m venv` کار نمی‌کند (نبود `python3-venv`/`ensurepip`)، یک `vendor/virtualenv.pyz` همراه پروژه باشد و به‌عنوان fallback استفاده شود.
- **پذیرش:** در یک کانتینر با `--network none` و با wheelهای موجود، نصب و `start.sh` موفق شود و `/health` جواب دهد.

### R-04 — اسکریپت‌های عملیاتی در ریشه
این فایل‌ها در ریشهٔ پروژه، executable، با `#!/usr/bin/env bash` و `set -Eeuo pipefail`:

| فایل | وظیفه |
|---|---|
| `install.sh` | نصب کامل، venv، migrate، collectstatic، ادمین، سرویس، فایروال، health |
| `start.sh` | شروع سرویس/پروسه و انتظار برای health |
| `stop.sh` | توقف graceful با timeout و fallback kill |
| `restart.sh` | restart سرویس و health |
| `update.sh` | backup، دریافت نسخهٔ جدید، نصب دپ‌ها، migrate، collectstatic، restart |
| `uninstall.sh` | حذف کامل پروژه و سرویس‌ها (با فلگ‌های ایمن) |
| `requirements.txt` | پین‌شده، معتبر، شامل gunicorn/whitenoise |

- همه `--help` انگلیسی داشته باشند.
- exit code غیرصفر در خطا؛ پیام خطا شامل راهنمای رفع انگلیسی باشد.
- لاگ در `logs/install.log`، `logs/app.log`، `logs/access.log`، `logs/error.log`.
- **پذیرش:** `bash -n` و `shellcheck` (در صورت وجود) بدون خطای بحرانی؛ `./install.sh --help` انگلیسی.

### R-05 — بازسازی اجباری venv در نصب
- اگر `$APP_DIR/.venv` وجود دارد، ابتدا با تأیید مسیر (`realpath` داخل `APP_DIR`) **حذف** و سپس venv تازه ساخته شود.
- هرگز venv خارج از `APP_DIR` حذف نشود.
- venv جدید با `python3 -m venv`؛ در صورت شکست، fallback به `vendor/virtualenv.pyz`.
- بعد از ساخت: `python -m pip install --upgrade pip` (آفلاین از wheelها، سپس آنلاین).
- **پذیرش:** اجرای دوبارهٔ `install.sh` روی نصب موجود، venv را از نو می‌سازد و داده‌ها (`db.sqlite3`، `media/`) حفظ می‌شوند.

### R-06 — پشتیبانی خودکار از معماری‌های مختلف
- `ARCH=$(uname -m)` فقط برای **گزارش** و انتخاب پوشهٔ wheel؛ تصمیم نهایی نصب با pip و tagهای wheel.
- پوشه‌های wheel مجاز: `wheels/` و `wheels/<platform-tag>/`؛ `--find-links` برای همه ساخته شود.
- `scripts/build_wheels.sh` بتواند برای `manylinux2014_x86_64` و `manylinux2014_aarch64` (و در صورت امکان `armv7l`) wheel دانلود کند:
  ```bash
  pip download -r requirements.txt -d wheels/<tag> \
    --only-binary=:all: --platform <tag> --python-version 3.12 --implementation cp
  ```
- اگر wheel منطبق نبود: (۱) نصب آنلاین از mirror/PyPI، (۲) ساخت از sdist در صورت وجود toolchain، (۳) خطای انگلیسی با دستور دقیق `build_wheels.sh` روی همان معماری.
- هیچ فایل wheel با نام هاردکد نصب نشود.
- **پذیرش:** روی `x86_64` و `aarch64` (با Docker buildx/QEMU در صورت وجود) نصب آفلاین موفق؛ روی معماری ناشناخته پیام خطای راهنما (نه crash) دیده شود.

### R-07 — سرویس auto-start / auto-run
- ساخت `/etc/systemd/system/expense.service` با:
  - `After=network-online.target`, `Wants=network-online.target`
  - `WorkingDirectory=$APP_DIR`, `EnvironmentFile=$APP_DIR/.env`
  - `ExecStart=$APP_DIR/.venv/bin/gunicorn config.wsgi:application --bind 0.0.0.0:8002 ...`
  - `Restart=always`, `RestartSec=3`, `User=` کاربر نصب، `UMask=0077`
  - `NoNewPrivileges=true`, `PrivateTmp=true`, `ProtectSystem=full`
- `systemctl daemon-reload && systemctl enable --now expense.service`.
- اگر systemd موجود نبود (کانتینر/OpenRC): fallback با `nohup` + PID در `run/expense.pid` + بلوک `@reboot` در crontab با مارکر `# expense-autostart` (قابل حذف در uninstall). فلگ `--no-systemd` هم پشتیبانی شود.
- **پذیرش:** پس از reboot (یا `systemctl restart`)، سرویس خودکار بالا بیاید؛ `systemctl is-enabled expense` = `enabled`.

### R-08 — حذف کامل با uninstall.sh
- `uninstall.sh` باید:
  1. سرویس را stop/disable کند، unit را حذف و `daemon-reload` کند؛
  2. بلوک cron، قاعدهٔ فایروالِ ایجادشده، و config nginxِ خودمان (اگر ساخته شده) را حذف کند؛
  3. `logs/`, `backups/`, `staticfiles/`, `run/`, `.venv/`, `db.sqlite3`, `media/`, `wheels/` و کل `APP_DIR` را حذف کند؛
  4. هیچ listener روی 8002 و هیچ فایل/سرویس مرتبط باقی نگذارد.
- چون اسکریپت داخل پوشه‌ای است که می‌خواهد حذف کند، ابتدا خودش را به `mktemp` کپی و از آنجا re-exec کند.
- فلگ‌ها: `--yes` (بدون تعامل)، `--keep-data` (انتقال `db.sqlite3` و `media/` به `/var/backups/expense-<ts>/` و چاپ مسیر)، `--purge-packages` (اختیاری برای حذف بسته‌های سیستمی نصب‌شده).
- پیش‌فرض (بدون `--yes`) برنامهٔ حذف را چاپ کند و تأیید تایپی انگلیسی بگیرد؛ با `--yes` کامل غیرتعاملی باشد.
- محافظ: اگر `APP_DIR` برابر `/`، خالی، یا خارج از مسیر انتظار بود، refuse کند.
- **پذیرش:** نصب در محیط disposable، سپس `./uninstall.sh --yes`؛ `systemctl status expense` = not-found، پوشه وجود ندارد، پورت آزاد است.

### R-09 — انتخابگر تاریخ/ساعت (الهام از HandyControl DateTimePicker)
مرجع رفتاری/بصری: `https://ghost1372.github.io/handycontrol/extend_controls/dateTimePicker/`
پیاده‌سازی باید **vanilla JS/CSS** و محلی باشد؛ کپی کد WPF نه، بلکه بازسازی همان تجربه در وب با هویت بصری پروژه.

- سه حالت اجباری:
  1. `date` — فقط تاریخ
  2. `time` — فقط ساعت
  3. `datetime` — **هر دو هم‌زمان در یک پنل** (تقویم + ستون‌های ساعت)
- حالت‌ها باید از یک کامپوننت واحد (`static/js/datetime-picker.js` + `static/css/datetime-picker.css`) بیایند؛ کد تکراری ممنوع.
- ظاهر: کارت گرد با هدر ماه/سال، ناوبری قبلی/بعدی، ردیف روزهای هفته، شبکهٔ ۶×۷، روز انتخاب‌شده با رنگ accent، «امروز» با outline، پنل ساعت با ستون‌های اسکرول‌شوندهٔ ساعت/دقیقه (و ثانیه در صورت فعال بودن)، دکمه‌های «تأیید/انصراف/امروز/الان/پاک کردن».
- فارسی: تقویم جلالی، نام ماه‌های فارسی، اعداد فارسی، هفته از شنبه، RTL.
- انگلیسی: تقویم میلادی، ماه‌های انگلیسی، اعداد لاتین، هفته از دوشنبه، LTR.
- ساعت ۲۴ ساعته در هر دو زبان؛ ثانیه به‌صورت پیش‌فرض در فرم‌ها خاموش و در فیلترها/جای لازم قابل فعال‌سازی (`data-with-seconds="1"`).
- مقدار واقعی فرم همیشه ISO و مستقل از زبان باشد (`YYYY-MM-DD`, `HH:MM[:SS]`, `YYYY-MM-DDTHH:MM[:SS]`)؛ نمایش، بومی‌شده است.
- ورودی‌های فعلی تاریخ/ساعت در همهٔ فرم‌ها (هزینه، درآمد، خودرو، نگهداری، فاکتور، تنظیمات و فیلترها) باید به این کامپوننت مهاجرت کنند؛ استفادهٔ مستقیم از `type="date"`/`type="time"` بومی مرورگر برای فیلدهای شمسی ممنوع.
- قابلیت‌ها: `min`/`max`، غیرفعال‌کردن روز، پاک کردن مقدار، بستن با `Esc`، تأیید با `Enter`، ناوبری با کلیدهای جهت، `aria-label` ترجمه‌شده، فوکوس تله‌دار در modal موبایل.
- موبایل: bottom-sheet؛ دسکتاپ: popover متصل به input؛ در هر دو، تغییر زبان/تم هنگام باز بودن پنل باید فوراً اعمال شود.
- API پیشنهادی:
  ```js
  new DateTimePicker(input, {
    mode: 'datetime', calendar: 'jalali', locale: 'fa',
    withSeconds: false, min: null, max: null, onChange: (iso) => {}
  })
  ```
  و در HTML: `data-picker`, `data-calendar`, `data-locale`, `data-with-seconds`, `data-min`, `data-max`.
- **پذیرش:** هر سه حالت در هر دو زبان باز و مقداردهی شوند؛ ۲۹ اسفند/۳۰ اسفند و سال کبیسه درست باشد؛ فیلتر تاریخ و ساعت و datetime هر سه کار کنند؛ خروجی فرم در DB میلادی/aware ذخیره شود.

### R-10 — آیکن Sign out
- در هدر **همهٔ صفحات احراز‌هویت‌شده** (و پنل ادمین) یک آیکن خروج واضح با tooltip/`aria-label` ترجمه‌شده باشد.
- خروج با **POST** و CSRF (الزام Django 5)؛ لینک GET ممنوع.
- پس از خروج: session flush، پیام «خروج انجام شد» ترجمه‌شده، هدایت به `/accounts/login/`.
- در صفحهٔ لاگین، اگر کاربر قبلاً وارد شده باشد، به صفحهٔ اصلی هدایت شود (بدون حلقه).
- آیکن باید در حالت offline هم از sprite محلی رندر شود.
- **پذیرش:** کلیک روی آیکن در FA و EN، session را پاک می‌کند و بازگشت با Back مرورگر صفحهٔ محافظت‌شده را نشان نمی‌دهد.

### R-11 — Timeout خودکار پس از ۱۵ دقیقه عدم فعالیت
- `SESSION_COOKIE_AGE = 900`، `SESSION_SAVE_EVERY_REQUEST = False`، `SESSION_EXPIRE_AT_BROWSER_CLOSE = True`.
- middleware اختصاصی `core.middleware.IdleTimeoutMiddleware`:
  - `last_activity` را در session نگه دارد؛
  - فقط درخواست‌های **فعالیت واقعی کاربر** آن را تازه کنند؛
  - مسیرهای مستثنی: `/health`, `/service-worker.js`, `/static/`, `/media/`, `/api/reminders` (پولینگ پس‌زمینه), `/offline/`;
  - اگر `now - last_activity > 900s` → logout، flush، redirect به لاگین با `?timeout=1`.
- در لاگین، `cycle_key()` و ثبت `last_activity`.
- سمت کلاینت (`static/js/idle-timer.js`): هشدار ترجمه‌شده در ثانیهٔ ۸۴۰ با شمارش معکوس و دکمهٔ «ماندن در سیستم» (فعالیت صریح)؛ در ۹۰۰ خودکار خروج. تایمر کلاینت فقط UX است؛ **مرجع نهایی سرور** است.
- درخواست‌های AJAX پس از انقضا باید `401 JSON` بگیرند و JS به لاگین هدایت کند (نه HTML redirect در میانهٔ fetch).
- روی پنل ادمین هم اعمال شود.
- **پذیرش:** با override تست (`SESSION_COOKIE_AGE=2`) یا `override_settings`، پس از بی‌فعالیتی session منقضی شود؛ پولینگ `/api/reminders` باعث تمدید نشود؛ پیام timeout در FA/EN درست باشد.

### R-12 — تقویم و ساعت محلی در همهٔ صفحات
- یک نوار/ویجت در هدر **base** که در همهٔ صفحات پروژه دیده شود: داشبورد، هزینه‌ها، درآمدها، فاکتورها، خودروها، تنظیمات، لاگین، صفحهٔ offline، صفحات خطای 403/404/500 و پنل ادمین.
- نمایش: `سال/ماه/روز`، نام کامل روز هفته، `ساعت:دقیقه:ثانیه`.
- فارسی: جلالی + اعداد فارسی + نام روز فارسی؛ انگلیسی: میلادی + اعداد لاتین + نام روز انگلیسی.
- ساعت هر ثانیه به‌روزرسانی شود؛ منبع زمان منطقهٔ زمانی سایت (`Asia/Tehran`) باشد، نه timezone مرورگر.
- پیاده‌سازی تبدیل جلالی در JS محلی (بدون وابستگی به `Intl` یا CDN) باشد تا در مرورگرهای قدیمی/آفلاین یکسان کار کند؛ مقدار اولیه از سرور تزریق شود تا از پرش (flicker) جلوگیری شود.
- تغییر زبان باید فوراً تقویم/اعداد/جهت را عوض کند، بدون reload اجباری.
- ساعت نباید باعث تمدید session شود (فقط JS).
- **پذیرش:** در هر دو زبان، در همهٔ صفحات مذکور، تاریخ/روز/ساعت درست و هم‌زمان با تغییر زبان به‌روز شود؛ اختلاف ثانیه با `date` سرور نداشته باشد.

### R-13 — Toggle تم روشن/تاریک
- آیکن خورشید/ماه در هدر همهٔ صفحات (شامل لاگین) با `aria-pressed` و tooltip ترجمه‌شده.
- `data-theme="light|dark"` روی `<html>`؛ همهٔ رنگ‌ها با CSS variables در `static/css/theme.css`.
- ذخیره در `localStorage` **و** کوکی `theme` (برای رندر بدون پرش در SSR)؛ اولین بازدید: `prefers-color-scheme`.
- اسکریپت inline کوچک در `<head>` قبل از CSS برای جلوگیری از FOUC.
- همهٔ اجزا: فرم‌ها، جداول، modalها، pickerها، نمودار SVG، scrollbar، focus ring، disabled، پیام‌ها، alertها، صفحهٔ لاگین، صفحات خطا و پنل ادمین.
- پالت‌ها باید هارمونیک و با کنتراست AA باشند؛ در dark از مشکی مطلق و در light از سفید مطلق برای سطوح اصلی استفاده نشود.
- **پذیرش:** تغییر تم بدون reload همهٔ صفحات را عوض کند؛ پس از reload انتخاب حفظ شود؛ هیچ عنصری با رنگ هاردکد در تم مخالف خوانا نماند.

### R-14 — Toggle زبان (FA/EN) و بومی‌سازی کامل
- منوی زبان در هدر همهٔ صفحات (شامل لاگین) با دو گزینه:
  - فارسی + پرچم ایران (SVG محلی) → `fa`
  - English + پرچم بریتانیا (SVG محلی) → `en`
- کلیک روی هر گزینه: `set_language`/ویو اختصاصی، ذخیرهٔ کوکی یک‌ساله (`LANGUAGE_COOKIE_AGE=31536000`)، `dir="rtl|ltr"` و `lang` روی `<html>`، ریدایرکت به همان صفحه.
- ویو تغییر زبان و صفحهٔ لاگین باید بدون احراز هویت در دسترس باشند (از `LoginRequiredMiddleware` مستثنی شوند)؛ وگرنه toggle روی صفحهٔ لاگین کار نمی‌کند.
- **فارسی:** کل UI، منوها، فرم‌ها، جداول، پیام‌ها، alertها، خطاهای اعتبارسنجی لاگین، خطاهای picker، نمودار، محورها، اعداد، تقویم شمسی، ساعت با اعداد فارسی.
- **انگلیسی:** همان مجموعه کامل به انگلیسی، اعداد لاتین، تقویم میلادی، ساعت لاتین.
- هیچ متن باقی‌ماندهٔ فارسی در حالت EN و هیچ متن انگلیسی در حالت FA (جز نام‌های خاص/برند) نباشد.
- رشته‌های JS از `json_script`/دیکشنری `window.APP_I18N` بیایند؛ هاردکد ممنوع.
- فرم‌های Django باید error messageهای ترجمه‌شده بدهند (Django fa/en + ترجمه‌های سفارشی).
- ورودی اعداد فارسی/عربی باید نرمال‌سازی شود (`۰-۹`, `٠-٩` → `0-9`) تا محاسبات و اعتبارسنجی درست کار کند.
- تاریخ‌ها در DB میلادی/UTC-aware ذخیره شوند؛ نمایش و ورودی بر اساس زبان.
- **پذیرش:** یک تست کامل دستی در هر دو زبان: ثبت هزینه با تاریخ شمسی/میلادی، خطای فرم، لاگین اشتباه، فیلتر، خروج؛ هیچ متن ترجمه‌نشده یا عدد نادرست دیده نشود.

### R-15 — زبان پیش‌فرض بر اساس IP (ایران/خارج)
- فقط در **اولین بازدید** و فقط وقتی کوکی زبان وجود ندارد اعمال شود؛ انتخاب صریح کاربر همیشه اولویت دارد.
- روش پیشنهادی بدون وابستگی اینترنتی: فایل `data/ir_ip_ranges.txt` شامل CIDRهای IPv4/IPv6 ایران، parse و cache در حافظه؛ `ipaddress` استاندارد پایتون. اسکریپت `scripts/update_ir_ranges.py` برای به‌روزرسانی دوره‌ای (اختیاری/آنلاین).
- زنجیرهٔ تصمیم:
  1. کوکی `django_language` → همان.
  2. IP عمومی داخل لیست ایران → `fa`.
  3. IP عمومی خارج ایران → `en`.
  4. IP خصوصی/loopback/نامشخص (LAN) → `fa` (پیش‌فرض نصب ایرانی).
  5. خطا/فایل نبود → `fa`.
- پشتیبانی `X-Forwarded-For` فقط با `TRUST_PROXY=1`؛ اولین IP معتبر انتخاب شود.
- هیچ درخواست شبکه‌ای در مسیر request انجام نشود (بدون تأخیر، بدون block شدن صفحه در حالت آفلاین).
- نتیجه در کوکی زبان ذخیره شود تا lookup تکرار نشود.
- **پذیرش:** با IPهای نمونهٔ ایران/خارج/خصوصی تست شود؛ در حالت قطع اینترنت صفحه بدون تأخیر و با زبان fallback باز شود.

### R-16 — فیلتر ستونی شبیه Excel روی همهٔ جداول
- روی **همهٔ جداول لیست** (هزینه‌ها، درآمدها، فاکتورها، خودروها، هزینه/نگهداری خودرو، جدول درآمد داشبورد و هر جدول جدید) دکمهٔ فیلتر در سرستون باشد.
- کلیک روی آیکن فیلتر (و در حالت موبایل، کلیک روی خود سرستون) یک popover باز کند شامل:
  - جستجوی متن داخل مقادیر،
  - «انتخاب همه/هیچ‌کدام»،
  - چک‌لیست مقادیر یکتا با تعداد (count)،
  - مرتب‌سازی صعودی/نزولی،
  - دکمه‌های «اعمال»، «انصراف» و **«پاک کردن فیلتر این ستون»**.
- فیلترها **سمت سرور** و در URL قابل اشتراک باشند (`?f_<field>=...`)؛ با pagination و sort حفظ شوند.
- یک دکمهٔ **«پاک کردن همهٔ فیلترها»** بالای جدول؛ آیکن فیلترِ فعال با رنگ accent و badge تعداد.
- ستون تاریخ → date picker؛ ستون ساعت → time picker؛ ستون تاریخ+ساعت → datetime picker؛ همه با کامپوننت R-09 و زبان فعلی.
- فیلتر تاریخ بازه‌ای (از/تا) + presets: امروز، این هفته، این ماه، این سال، همه — همه ترجمه‌شده.
- مقادیر خالی/NULL یک گزینهٔ جداگانه داشته باشند.
- نام فیلدها در بک‌اند whitelist شوند؛ تزریق ORM/`raw` ممنوع.
- بدون JS هم فرم GET سادهٔ fallback کار کند (حداقل فیلتر متنی).
- **پذیرش:** در هر جدول، فیلتر یک/چند مقدار، تاریخ، ساعت، datetime، پاک‌کردن ستون و پاک‌کردن همه در FA/EN کار کند؛ رفرش صفحه فیلترها را حفظ کند؛ صفحه‌بندی فیلتر را از دست ندهد.

### R-17 — انتخابگر متناسب با نوع فیلد در فیلترها
- منطق انتخاب picker باید از نوع فیلد در specification جدول بیاید (`date`, `time`, `datetime`, `text`, `number`, `choice`).
- اگر فیلدی هم تاریخ و هم ساعت دارد، **یک** picker ترکیبی باز شود نه دو فیلد جدا.
- اگر فقط تاریخ است، بخش ساعت مخفی/غیرفعال باشد؛ اگر فقط ساعت است، تقویم مخفی باشد.
- زبان و تم picker با صفحه هم‌زمان باشد؛ تغییر زبان در حالت باز، پنل را re-render کند.
- **پذیرش:** با باز کردن فیلتر هر ستون، نوع picker درست باشد و مقدار خروجی با فرمت ISO به query string برود.

### R-18 — آیکون‌ها و assetهای کاملاً آفلاین
- همهٔ آیکون‌ها به‌صورت SVG محلی (sprite یا فایل) با `fill="currentColor"`؛ بدون فونت‌آیکون CDN و بدون ایموجی به‌عنوان آیکون اصلی.
- پرچم‌ها SVG محلی؛ آیکون‌های PWA/manifest محلی؛ favicon محلی.
- فونت‌ها local woff2 با `@font-face` و `font-display: swap`؛ بدون Google Fonts.
- اسکریپت `scripts/check_offline_assets.sh` باید:
  - همهٔ `http(s)://`های قالب‌ها/استاتیک را پیدا کند،
  - فقط namespaceهای مجاز XML را whitelist کند،
  - در صورت منبع خارجی، exit 1 بدهد.
- **پذیرش:** بعد از بارگذاری اولیه، در حالت Offline مرورگر، همهٔ آیکون‌ها/فونت‌ها/پرچم‌ها/پیکرها بدون آیکون شکسته یا 404 نمایش داده شوند.

### R-19 — هارمونی فونت/رنگ در تم روشن و تاریک
- فونت فارسی: `Vazirmatn` (وزن‌های 400/500/600/700)؛ انگلیسی: `Inter`؛ هر دو محلی.
- مقیاس تایپوگرافی ثابت (12/14/16/18/24/32) و line-height مناسب فارسی/انگلیسی.
- پالت‌ها با CSS variables و کنتراست AA؛ رنگ‌های semantic (`success`, `warning`, `danger`, `info`) در هر دو تم بازتعریف شوند.
- جدول‌ها، نمودار، picker، modal، dropdown و scrollbar از همان متغیرها استفاده کنند؛ رنگ هاردکد ممنوع.
- حالت hover/focus/active/disabled در هر دو تم قابل‌تشخیص باشد.
- **پذیرش:** بررسی چشمی + Lighthouse/axe در صورت امکان؛ هیچ متن کم‌کنتراست یا ناهماهنگ در دو تم دیده نشود.

### R-20 — ساخت ادمین در نصب
- `install.sh` پس از migrate، دستور مدیریتی `python manage.py ensure_admin` را اجرا کند.
- دستور `core/management/commands/ensure_admin.py`:
  - کاربر `admin` را با `get_or_create` بسازد،
  - `is_staff=True`, `is_superuser=True`, `is_active=True`،
  - رمز را روی `ADMIN_PASSWORD` (پیش‌فرض `admin+123456`) تنظیم کند،
  - **idempotent** باشد؛ در نصب مجدد رمز را طبق الزام نصب تنظیم کند (و این را در لاگ انگلیسی بنویسد).
- `update.sh` به‌صورت پیش‌فرض رمز را عوض نکند؛ فقط با `--reset-admin`.
- پسورد در فایل `.env` با `chmod 600`؛ در خروجی نصب یک‌بار چاپ شود.
- README و seed demo هم از `admin+123456` استفاده کنند (یا seed دیگر رمز پیش‌فرض نگذارد).
- **پذیرش:** نصب تازه → ورود با `admin` / `admin+123456` موفق؛ اجرای دوبارهٔ install → همان ورود موفق؛ لاگ نصب انگلیسی.

### R-21 — خروجی نصب فقط انگلیسی
- تمام متن‌های `install.sh`, `update.sh`, `uninstall.sh`, `start.sh`, `stop.sh`, `restart.sh`, `requirements.txt` comments، `.env.example`، unit systemd و پیام‌های `ensure_admin` انگلیسی و ASCII باشند.
- تست خودکار: خروجی کامل اسکریپت‌ها را ذخیره کرده و با regex بازهٔ یونیکد فارسی/عربی (`[\x{0600}-\x{06FF}]`) بررسی شود؛ نتیجه باید خالی باشد.
- نام سرویس/پوشه/متغیرها انگلیسی.
- **پذیرش:** `./install.sh --help | grep -P '[\x{0600}-\x{06FF}]'` هیچ خروجی ندهد؛ همین برای سایر اسکریپت‌ها.

### R-22 — بدون خطا، اجرای صحیح، رفع باگ
- `python manage.py check` بدون error.
- `python manage.py makemigrations --check --dry-run` بدون تغییر گم‌شده.
- `python manage.py test` سبز.
- `collectstatic --noinput` بدون error.
- هیچ 500 در مسیرهای اصلی؛ لاگ `logs/error.log` خالی از Traceback در smoke test.
- باگ‌های موجود مرتبط با این تسک (ترجمهٔ ناقص، تاریخ اشتباه، session، تم، asset خارجی، اسکریپت‌های ناقص) رفع شوند.
- نسخه‌ها: `APP_VERSION` و `CACHE_VERSION` سرویس‌ورکر با هر تغییر asset افزایش یابند.
- **پذیرش:** همهٔ دستورات بالا با خروجی واقعی در `docs/PROGRESS.md`.

### R-23 — انتشار در GitHub
- مخزن: `https://github.com/HadiJad/expense` (اگر وجود ندارد ساخته شود).
- `.gitignore` حداقل شامل: `.venv/`, `db.sqlite3`, `media/`, `logs/`, `backups/`, `.env`, `staticfiles/`, `run/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.idea/`, `.vscode/`, `*.sqlite3-journal`.
- قبل از commit: اسکن راز (`git grep` برای `SECRET_KEY`, `admin123`, `password`)، حذف فایل‌های حساس، تست‌ها سبز.
- commitهای فازی با Conventional Commits؛ در پایان tag `v1.0.0`.
- `scripts/publish_github.sh`:
  - `gh auth status` را چک کند،
  - اگر repo نیست: `gh repo create HadiJad/expense --private --source=. --remote=origin --push` (visibility از env)،
  - اگر هست: remote را تنظیم و `git push -u origin main` (بدون force)،
  - tag را push کند.
- اگر `gh` نصب/احراز نشده بود: **توقف + گزارش دقیق**، نه push به حساب دیگر.
- README به‌روزرسانی شود: پورت 8002، اسکریپت‌ها، ادمین، نصب آفلاین، LAN، سرویس، uninstall، لینک repo.
- **پذیرش:** `gh repo view HadiJad/expense` موفق؛ `git ls-remote` شامل `main` و tag؛ هیچ فایل حساسی در repo نیست.

---

## 5) طراحی فنی پیشنهادی

### 5.1 ساختار فایل‌های جدید/تغییریافته
```text
expense/
├── TASK.md, AGENTS.md, CLAUDE.md
├── install.sh, start.sh, stop.sh, restart.sh, update.sh, uninstall.sh
├── requirements.txt
├── .env.example
├── .gitignore
├── config/
│   ├── settings.py          # env-based, prod-ready
│   └── urls.py              # media محافظت‌شده، health، i18n
├── core/
│   ├── middleware.py        # IdleTimeout, GeoLanguage, PermissionsPolicy
│   ├── i18n.py              # اعداد/تاریخ/ساعت بومی
│   ├── geo.py               # خواندن CIDRهای ایران
│   ├── filters.py           # فیلتر ستونی عمومی
│   ├── widgets.py           # Date/Time/DateTime picker widgets
│   ├── management/commands/ensure_admin.py
│   └── views.py             # media محافظت‌شده، language toggle
├── data/ir_ip_ranges.txt
├── static/
│   ├── css/theme.css, datetime-picker.css, table-filters.css
│   ├── js/datetime-picker.js, table-filters.js, idle-timer.js, header-clock.js
│   ├── fonts/vazirmatn/*.woff2, inter/*.woff2
│   └── icons/*.svg + sprite.svg
├── templates/partials/column_filter.html, idle_modal.html
├── scripts/build_wheels.sh, check_offline_assets.sh, update_ir_ranges.py,
│           publish_github.sh, smoke_test.sh
├── vendor/virtualenv.pyz
├── deploy/nginx.conf.example
└── docs/PROGRESS.md
```

### 5.2 تنظیمات محیطی (`.env`)
```dotenv
DEBUG=0
SECRET_KEY=<random-64-chars>
ALLOWED_HOSTS=localhost,127.0.0.1,<server-ip>,<lan-ip>
CSRF_TRUSTED_ORIGINS=http://<server-ip>:8002,http://<lan-ip>:8002
PORT=8002
SITE_TIMEZONE=Asia/Tehran
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin+123456
ADMIN_EMAIL=admin@example.com
TRUST_PROXY=0
GEOIP_MODE=local
```
- `settings.py` باید بدون `python-dotenv` هم قابل اجرا باشد (loader کوچک داخلی) یا از `python-dotenv` پین‌شده استفاده کند.
- `SECRET_KEY` در نصب با `secrets.token_urlsafe(64)` تولید شود.
- `DEBUG=False` در پروداکشن؛ `STATIC_ROOT=staticfiles/`؛ `STATICFILES_STORAGE=whitenoise.storage.CompressedManifestStaticFilesStorage` (پس از مهاجرت همهٔ لینک‌ها به `{% static %}`).
- `SECURE_CONTENT_TYPE_NOSNIFF=True`, `X_FRAME_OPTIONS='DENY'`, `SESSION_COOKIE_HTTPONLY=True`, `CSRF_COOKIE_SAMESITE='Lax'`؛ HSTS/SSL فقط با `HTTPS=1`.

### 5.3 ترتیب middleware
```text
Security
Session
Locale
GeoLanguageFallback      # فقط اگر کوکی زبان نبود
Common
Csrf
Authentication
LoginRequired
IdleTimeout              # بعد از Authentication
Messages
Clickjacking
PermissionsPolicy
```
- `ForceDefaultLanguageMiddleware` فعلی حذف/ادغام شود؛ نباید انتخاب کاربر یا geo را override کند.

### 5.4 سرویس systemd (نمونه)
```ini
[Unit]
Description=Expense accounting web app
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=<app-user>
Group=<app-group>
WorkingDirectory=<APP_DIR>
EnvironmentFile=<APP_DIR>/.env
ExecStart=<APP_DIR>/.venv/bin/gunicorn config.wsgi:application \
  --bind 0.0.0.0:8002 --workers 3 --timeout 120 \
  --access-logfile <APP_DIR>/logs/access.log \
  --error-logfile <APP_DIR>/logs/error.log
Restart=always
RestartSec=3
UMask=0077
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ReadWritePaths=<APP_DIR>

[Install]
WantedBy=multi-user.target
```

### 5.5 سرو کردن media در پروداکشن
- whitenoise فقط static را سرو می‌کند؛ برای `media/` (تصاویر فاکتور) یک ویو محافظت‌شده با `login_required` اضافه شود تا فقط کاربر واردشده به فایل دسترسی داشته باشد.
- مسیرها از path traversal محافظت شوند (`resolve()` داخل `MEDIA_ROOT`).
- در صورت استفاده از nginx، `X-Accel-Redirect`/`internal` نمونه در `deploy/nginx.conf.example` مستند شود.

### 5.6 قرارداد فیلترها
```text
?f_category__in=1,2
&f_date__gte=2026-01-01&f_date__lte=2026-01-31
&f_time__gte=08:00&f_time__lte=17:30
&f_amount__gte=100000
&f_title__icontains=قبض
&sort=-date
```
- helper: `apply_column_filters(request, queryset, spec)` با spec شامل نوع فیلد، lookup مجاز، label و choices.
- تاریخ‌ها در مرز روز به timezone سایت تبدیل شوند (`zoneinfo.ZoneInfo("Asia/Tehran")`).
- شمارش مقادیر برای popover با `annotate(Count)` و محدود به queryset فعلی.

### 5.7 i18n سمت JS
- در `base.html`:
  ```html
  {{ i18n|json_script:"app-i18n" }}
  ```
- `static/js/i18n.js` مقادیر را می‌خواند و `t(key)` می‌دهد؛ هیچ متن هاردکد در JS.
- اعداد/تاریخ در JS از توابع `formatNumber`, `formatDate`, `formatTime` با locale فعلی.

---

## 6) فازبندی اجرا (اجباری)

> بعد از هر فاز: تست، ثبت شاهد در `docs/PROGRESS.md`، commit. اگر فازی به فاز قبل وابسته است، ترتیب را نشکن.

### فاز ۰ — Audit و Baseline
- اجرای `python manage.py check`, `test`, `collectstatic` و ثبت وضعیت فعلی.
- فهرست شکاف‌ها نسبت به R-01..R-23 در `docs/PROGRESS.md`.
- بررسی assetهای خارجی، `DEBUG=True`، `SECRET_KEY` هاردکد، `ALLOWED_HOSTS`، نسخهٔ `requirements.txt`، وضعیت ترجمه.
- **خروج:** baseline مستند، بدون تغییر رفتاری.

### فاز ۱ — Config و Production Readiness
- `.env` loader، `.env.example`، `DEBUG=False` پیش‌فرض پروداکشن، `ALLOWED_HOSTS` env، `SECRET_KEY` تولیدی.
- gunicorn + whitenoise + `STATIC_ROOT` + media محافظت‌شده.
- `ensure_admin` و اصلاح seed/README.
- `requirements.txt` معتبر (حذف `tesseract-ocr*`، افزودن gunicorn/whitenoise/python-dotenv).
- **خروج:** `manage.py check --deploy` بدون error، health در حالت prod.

### فاز ۲ — هویت بصری، i18n، Session
- تم روشن/تاریک با CSS variables + بدون FOUC.
- toggle زبان + پرچم‌ها + `dir/lang` + اعداد/تقویم بومی.
- هدر ساعت/تاریخ در همهٔ صفحات.
- signout icon + `IdleTimeoutMiddleware` + `idle-timer.js` + پیام timeout.
- GeoLanguage بر اساس CIDRهای ایران.
- تکمیل ترجمه‌ها (fa/en) و حذف متن هاردکد.
- **خروج:** جابه‌جایی FA/EN/تم روی همهٔ صفحات، timeout با تست، geo با IPهای نمونه.

### فاز ۳ — DateTimePicker
- کامپوننت واحد `datetime-picker.js/css` برای date/time/datetime.
- ویجت‌های Django و مهاجرت همهٔ فیلدهای تاریخ/ساعت.
- حالت ترکیبی و جدا، جلالی/میلادی، RTL/LTR، کیبورد، موبایل.
- **خروج:** تست دستی سه حالت در دو زبان + ذخیرهٔ صحیح در DB.

### فاز ۴ — فیلتر ستونی جداول
- `core/filters.py` + `templates/partials/column_filter.html` + `table-filters.js`.
- اعمال روی همهٔ جداول لیست.
- picker متناسب با نوع ستون + presets + پاک‌کردن همه.
- **خروج:** فیلتر/پاک‌سازی/pagination/URL در دو زبان.

### فاز ۵ — آفلاین و Asset
- محلی‌سازی فونت/آیکون/پرچم؛ حذف همهٔ CDNها.
- به‌روزرسانی Service Worker و `CACHE_VERSION`، کش فقط shell/static (نه HTML داده‌دار).
- `scripts/check_offline_assets.sh` و اجرای آن.
- **خروج:** تست Offline مرورگر بدون 404؛ اسکریپت check سبز.

### فاز ۶ — اسکریپت‌ها، سرویس، نصب چندمعماری
- `install.sh`, `start.sh`, `stop.sh`, `restart.sh`, `update.sh`, `uninstall.sh`.
- systemd + fallback nohup/cron + firewall + logrotate (اختیاری).
- `build_wheels.sh`، wheelهای آفلاین، `virtualenv.pyz`.
- **خروج:** نصب تازه/مجدد/آفلاین، start/stop/restart/update/uninstall، health.

### فاز ۷ — تست، رفع باگ، مستندات
- تست‌های واحد جدید + smoke test + shellcheck.
- رفع باگ‌های یافت‌شده؛ بدون رگرسیون.
- به‌روزرسانی README و `docs/PROGRESS.md`.
- **خروج:** همهٔ تست‌ها سبز؛ چک‌لیست بخش ۷ کامل.

### فاز ۸ — انتشار GitHub
- `.gitignore`، پاک‌سازی رازها، commitهای نهایی، tag.
- ساخت/به‌روزرسانی `HadiJad/expense` و push.
- **خروج:** repo قابل مشاهده، `main` و tag، README درست، بدون فایل حساس.

---

## 7) معیارهای پذیرش نهایی (Definition of Done)

- [ ] **R-01** سرویس روی `0.0.0.0:8002`؛ `/health` از localhost و LAN جواب می‌دهد.
- [ ] **R-02** فایروال برای 8002 (در صورت وجود) باز/بسته می‌شود؛ نمونهٔ nginx موجود است.
- [ ] **R-03** نصب آفلاین با `--network none` موفق؛ Tesseract اختیاری.
- [ ] **R-04** هر ۷ فایل اسکریپت/requirements موجود، executable، `--help` انگلیسی.
- [ ] **R-05** venv قدیمی حذف و تازه ساخته می‌شود؛ داده حفظ می‌شود.
- [ ] **R-06** نصب روی x86_64 و aarch64 (در حد امکان)؛ بدون خطای هاردکد معماری.
- [ ] **R-07** `systemctl is-enabled expense` = enabled؛ بعد از reboot بالا می‌آید.
- [ ] **R-08** `uninstall.sh --yes` همه‌چیز را حذف می‌کند؛ سرویس/پورت/پوشه باقی نمی‌ماند.
- [ ] **R-09** picker سه‌حالته در دو زبان؛ سال کبیسه/اسفند درست.
- [ ] **R-10** آیکن خروج در همهٔ صفحات؛ POST+CSRF؛ session پاک می‌شود.
- [ ] **R-11** timeout 900 ثانیه؛ پولینگ تمدید نمی‌کند؛ پیام ترجمه‌شده.
- [ ] **R-12** ساعت/تاریخ/روز هفته در همهٔ صفحات شامل لاگین/آفلاین/ادمین.
- [ ] **R-13** تم روشن/تاریک روی همهٔ اجزا؛ بدون FOUC؛ حفظ انتخاب.
- [ ] **R-14** FA/EN کامل؛ اعداد/تقویم/خطاها/alertها بومی؛ بدون متن گم‌شده.
- [ ] **R-15** IP ایران→fa، خارج→en، LAN→fallback؛ بدون تأخیر آفلاین.
- [ ] **R-16** فیلتر Excel-like همهٔ جداول + پاک‌کردن ستون/همه + URL/pagination.
- [ ] **R-17** picker درست بر اساس نوع ستون (date/time/datetime).
- [ ] **R-18** بدون CDN؛ آیکون/فونت/پرچم در Offline سالم؛ check script سبز.
- [ ] **R-19** هارمونی رنگ/فونت و کنتراست در دو تم.
- [ ] **R-20** ورود `admin` / `admin+123456` بعد از نصب؛ idempotent.
- [ ] **R-21** خروجی همهٔ اسکریپت‌ها فقط انگلیسی/ASCII.
- [ ] **R-22** `check`، `makemigrations --check`، `test`، `collectstatic` سبز؛ بدون 500.
- [ ] **R-23** repo `HadiJad/expense` با `main` + tag و README به‌روز؛ بدون راز.

---

## 8) طرح تست و شواهد

### 8.1 دستورات پایه (خروجی را در PROGRESS ثبت کن)
```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity=2
python manage.py collectstatic --noinput
python manage.py check --deploy
bash -n install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
shellcheck install.sh start.sh stop.sh restart.sh update.sh uninstall.sh || true
./scripts/check_offline_assets.sh
```

### 8.2 تست‌های واحد پیشنهادی
- `IdleTimeoutMiddleware`: کاربر واردشده، گذشت 901 ثانیه → logout؛ درخواست مستثنی → تمدید نشود.
- `GeoLanguage`: IP ایرانی، خارجی، خصوصی، بدون کوکی، با کوکی صریح.
- `i18n`: تبدیل ارقام فارسی/عربی، format تاریخ جلالی/میلادی، مرز نیمه‌شب Tehran.
- `filters`: whitelist، `__in`، بازهٔ تاریخ، تزریق نام فیلد نامعتبر → نادیده/خطای امن.
- `widgets`: رندر `data-picker` درست برای date/time/datetime.
- `ensure_admin`: ایجاد، idempotency، رمز درست.
- صفحات: لاگین، خروج POST، دسترسی media بدون لاگین → redirect/403.

### 8.3 تست نصب (در محیط disposable)
```bash
# جدید
sudo ./install.sh
curl -fsS http://127.0.0.1:8002/health
systemctl is-enabled expense
# آفلاین (در صورت Docker)
docker run --rm --network none -v "$PWD":/app -w /app ubuntu:24.04 \
  bash -lc './install.sh --no-systemd && ./start.sh && curl -fsS http://127.0.0.1:8002/health'
# حذف
sudo ./uninstall.sh --yes
```
- تست x86_64 و aarch64 با buildx/QEMU در صورت وجود؛ در غیر این صورت ثبت محدودیت.
- بررسی نبود متن فارسی در خروجی:
  ```bash
  sudo ./install.sh --help | grep -P '[\x{0600}-\x{06FF}]' && exit 1 || true
  ```

### 8.4 تست مرورگر (دستی، هر دو زبان)
1. لاگین اشتباه → پیام بومی.
2. ورود → هدر ساعت/تاریخ/روز، تم، زبان، خروج.
3. تغییر تم و زبان در همهٔ صفحات؛ reload.
4. ثبت هزینه با picker تاریخ/ساعت/ترکیبی؛ ویرایش.
5. فیلتر هر ستون؛ پاک‌کردن؛ pagination.
6. ۱۵ دقیقه بی‌فعالیتی (یا override) → خروج + پیام.
7. DevTools → Offline → آیکون/فونت/پرچم سالم.
8. موبایل: bottom-sheet picker، منوی فشرده، جدول responsive.

### 8.5 Smoke test خودکار
`scripts/smoke_test.sh`:
- health، صفحهٔ لاگین (200)، لاگین با curl و CSRF، دسترسی صفحهٔ اصلی، خروج، بررسی 404/500، بررسی assetهای اصلی.

---

## 9) قالب گزارش نهایی (فارسی)

```markdown
# گزارش تحویل پروژه

## خلاصه
...

## فازهای انجام‌شده
| فاز | وضعیت | شاهد |
|---|---|---|

## فایل‌های کلیدی تغییر‌یافته
...

## تست‌ها (خروجی واقعی)
- manage.py check: ...
- test: ... (N passed)
- shellcheck: ...
- offline assets: ...
- install/smoke: ...

## دسترسی‌ها
- URL: http://<ip>:8002/
- Admin: admin / admin+123456
- Service: expense.service

## GitHub
- Repo: https://github.com/HadiJad/expense
- Branch/Commit/Tag: ...

## محدودیت‌ها و کارهای باقی‌مانده
...

## گام بعدی پیشنهادی
...
```

---

## 10) پیوست‌ها

### A) گزینه‌های اسکریپت‌ها
| اسکریپت | گزینه‌ها |
|---|---|
| `install.sh` | `--port 8002`, `--no-systemd`, `--reset-admin`, `--user <name>`, `--no-firewall`, `--help` |
| `start.sh` | `--help` |
| `stop.sh` | `--force`, `--help` |
| `restart.sh` | `--help` |
| `update.sh` | `--rebuild-venv`, `--reset-admin`, `--no-backup`, `--help` |
| `uninstall.sh` | `--yes`, `--keep-data`, `--purge-packages`, `--help` |

### B) نمونهٔ خروجی نصب (انگلیسی)
```text
[INFO] Project directory: /opt/expense
[INFO] Architecture: x86_64, Python: 3.12
[INFO] Removing existing virtual environment...
[INFO] Creating virtual environment...
[INFO] Installing dependencies (offline wheels first)...
[OK]   Dependencies installed.
[INFO] Applying database migrations...
[INFO] Collecting static files...
[INFO] Ensuring admin user 'admin'...
[OK]   Admin user is ready.
[INFO] Installing systemd service 'expense.service'...
[OK]   Service enabled and started.
[OK]   Health check passed.
------------------------------------------------------------
Expense is running:
  Local:  http://127.0.0.1:8002/
  LAN:    http://192.168.1.10:8002/
  Admin:  admin / admin+123456
  Logs:   /opt/expense/logs/
------------------------------------------------------------
```

### C) چک‌لیست امنیتی
- [ ] `.env` با `chmod 600` و خارج از git.
- [ ] `DEBUG=False` در سرویس.
- [ ] `SECRET_KEY` تصادفی و ≥ 50 کاراکتر.
- [ ] media فقط برای کاربر لاگین‌شده.
- [ ] خروج POST+CSRF.
- [ ] `ALLOWED_HOSTS` محدود (بدون `*` مگر با تصمیم صریح).
- [ ] کوکی‌ها `HttpOnly`/`SameSite=Lax`.
- [ ] بدون Traceback/مسیر حساس در پاسخ خطای پروداکشن (قالب 500 سفارشی).

### D) ریسک‌ها و تصمیم‌های آگاهانه
- **SQLite + gunicorn چند worker:** برای تک‌کاربره قابل قبول؛ در صورت رشد، PostgreSQL در تسک جدا.
- **لیست CIDR ایران:** ممکن است با گذشت زمان قدیمی شود؛ اسکریپت به‌روزرسانی و fallback مستند شده است.
- **Tesseract آفلاین:** بستهٔ سیستمی است و در wheel نمی‌آید؛ نبودش graceful است.
- **aarch64/armv7:** wheelهای Pillow ممکن است موجود نباشند؛ fallback source-build/آنلاین مستند است.
- **پنل ادمین:** تم/ساعت/زمان‌سنجی اعمال می‌شود؛ ترجمهٔ ادمین از Django می‌آید.
- **رمز پیش‌فرض:** طبق الزام پروژه ثابت است؛ در README هشدار تغییر رمز بعد از تحویل درج شود.

---

**پایان سند.** هر تغییری در این الزامات باید در همین فایل و با bump نسخه ثبت شود.




