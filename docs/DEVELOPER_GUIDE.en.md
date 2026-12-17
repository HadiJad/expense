# Developer Guide (English)

**Project:** Expense Accounting Assistant (`expense`)
**Repository:** <https://github.com/HadiJad/expense>
**Version:** 1.0 — 2026-12-12
**Audience:** developers who install, extend, update or deploy the project.

This document is self-contained. The Persian counterpart is `docs/DEVELOPER_GUIDE.fa.md`; you do not need it to work on the project.

---

## 1. What this project is

A single-user accounting assistant built with Django 5.2 and SQLite. It manages
general expenses, income, invoices with OCR, vehicles and maintenance schedules,
and provides a dashboard. The UI is bilingual (Persian/English), supports Jalali
and Gregorian calendars, has light/dark themes, a live header clock, and a PWA
shell for offline viewing.

**Implemented today**

- Session login/logout, protected media, `/health` endpoint.
- Dashboard with expense/income chart, reminders, recent transactions, settings.
- General expenses and income (CRUD), categories, Jalali date/time entry.
- Invoice upload, optional Tesseract OCR, review and conversion to expenses.
- Vehicles, car expenses, maintenance types/schedules, dashboard toggles.
- FA/EN language switch, RTL/LTR, localized digits and calendars.
- Light/dark theme, live header clock on all pages.
- Service worker/PWA shell, manifest and offline page.
- 15-minute idle timeout (server-side) and header profile menu (user name + logout).
- Operational scripts: install/start/stop/restart/update/uninstall.
- Production mode with gunicorn + WhiteNoise on port **8002**.

**Roadmap defined in `TASK.md` (Persian)**

- Excel-like per-column filters on every table.
- One unified date/time/datetime picker inspired by HandyControl.
- IP-based default language (Iran -> fa, outside -> en).
- Full offline wheel bundle for every architecture and a polished installer UX.
- End-to-end acceptance checks and GitHub release flow.

`TASK.md` is the acceptance specification for that roadmap. This guide explains
the code that exists now and how to extend it safely.

---

## 2. Requirements

| Component | Requirement |
|---|---|
| Python | 3.10 – 3.13 |
| Database | SQLite (bundled with Python) |
| OS | Linux (systemd recommended); macOS/Windows for development |
| Port | 8002 |
| Optional | Tesseract OCR + `fas` language data for invoice recognition |
| Optional | `git`, `gh` CLI for publishing |

Tesseract is **not** a pip package. On Debian/Ubuntu:

```bash
sudo apt install tesseract-ocr tesseract-ocr-fas
```

Without it the app still runs; uploaded invoices stay in the **pending** state.

---

## 3. Quick start (development)

```bash
git clone https://github.com/HadiJad/expense.git
cd expense

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# For local development set DEBUG=1 in .env (and keep ALLOWED_HOSTS=*)
# or export DEBUG=1 before running.

python manage.py migrate
python manage.py ensure_admin      # admin / admin+123456 by default
python manage.py runserver 0.0.0.0:8002
```

Open <http://127.0.0.1:8002/> and sign in with `admin` / `admin+123456`.
If you copied `.env.example`, it contains `DEBUG=0`; either change it to `1`
for development or rely on WhiteNoise after `collectstatic`. For normal
development use `DEBUG=1` so static files are served by Django and the service
worker is not registered.

Useful commands:

```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py test
python manage.py collectstatic --noinput
python manage.py shell
```

---

## 4. Production install (one command)

```bash
# Prefer a location the service user can read, for example /opt/expense.
sudo mkdir -p /opt && sudo chown "$USER" /opt
git clone https://github.com/HadiJad/expense.git /opt/expense
cd /opt/expense
sudo ./install.sh
```

`install.sh` performs these steps (English output only):

1. Validates Python >= 3.10 and reports the architecture.
2. Removes the existing `.venv` (inside the project only) and creates a new one.
3. Installs `requirements.txt` from local `wheels/` first, then the package index.
4. Generates `.env` with a random `SECRET_KEY`, detected host names and
   `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` for port 8002.
5. Runs migrations, `collectstatic`, and creates/updates the `admin` user.
6. Installs and enables `expense.service` (gunicorn, `0.0.0.0:8002`).
7. Opens port 8002 in `ufw`/`firewalld` when active.
8. Waits for `/health` and prints local/LAN URLs and credentials.

Options:

| Option | Meaning |
|---|---|
| `--port 8002` | Listen port (initial install) |
| `--user NAME` | Run the service as this user |
| `--no-systemd` | No systemd; use nohup + `@reboot` cron fallback |
| `--no-firewall` | Do not modify firewall rules |
| `--help` | English help |

Logs: `logs/install.log`, `logs/access.log`, `logs/error.log`.

### Offline installation

The repository contains a complete wheel set for **CPython 3.14 on x86_64
Linux** (`wheels/README.md` lists every package). For any other Python
version, OS or CPU architecture, rebuild the set first.

On a machine with internet, download wheels for the target machine:

```bash
bash scripts/build_wheels.sh
# or cross-download in a compatible environment, see section 13
```

Copy the repository (including `wheels/`) to the offline server and run:

```bash
sudo ./install.sh
```

The installer tries `pip install --no-index --find-links wheels ...` first.
Tesseract remains optional and is not required for installation.

### LAN access

The service binds to `0.0.0.0:8002`. From another device on the LAN open
`http://<server-lan-ip>:8002/`. If the host name is not in `ALLOWED_HOSTS`,
add it to `.env` and restart. Do **not** expose this single-user app directly
to the public internet without HTTPS and a reverse proxy.

---

## 5. Day-to-day operations

```bash
./start.sh                     # start and wait for /health
./stop.sh                      # graceful stop (--force for SIGKILL)
./restart.sh                   # restart and health check
./update.sh                    # backup, pull latest GitHub commit, migrate, collectstatic, restart
./uninstall.sh --yes           # remove app + service (see below)
./scripts/smoke_test.sh        # health, login page, static files, login flow
```

`update.sh` (run with `sudo` for a systemd install) first verifies that
`.env`, `db.sqlite3` (`-wal/-shm` too), `media/`, `logs/` and `backups/` are
git-ignored and untracked, then creates `backups/YYYYmmdd-HHMMSS/` using the
SQLite online backup API plus media and `.env`. It refuses to continue when
tracked files have local edits or when the local branch has diverged from
`origin`, and never resets, force-pushes or rebases. It then fetches `origin`,
fast-forwards with `git merge --ff-only`, installs dependencies offline-first,
stops the service, runs migrations and collectstatic, restarts the service and
checks `/health`. The last five successful backups are kept. Options:
`--branch`, `--no-backup`, `--no-pull`, `--rebuild-venv`, `--reset-admin`.

`uninstall.sh`:

- Removes the systemd unit, disables the service, reloads systemd.
- Removes the firewall rule and `# expense-autostart` cron entry if present.
- Re-executes itself from `/tmp`, then deletes the whole project directory.
- With `--keep-data`, moves `db.sqlite3`, `media/` and `backups/` to
  `/var/backups/expense-<timestamp>/` (or `$HOME` when not root).
- Without `--yes`, it prints the plan and requires typing `YES`.

---

## 6. Repository layout

```text
expense/
├── config/                  Django project settings, URLs, WSGI
├── core/                    Jalali helpers, geo (Iran IP lookup), widgets,
│                            middleware, health, protected media, template tags
├── data/                    ir_ip_ranges.txt (offline Iran CIDRs)
├── expenses/                Category, Expense, Income, Invoice, OCR
├── vehicles/                Vehicle, CarExpense, maintenance schedules
├── dashboard/               Dashboard, chart, reminders API, settings
├── templates/               base.html, login, app pages, partials, admin
├── static/                  css/, js/, icons/, manifest, service_worker
├── locale/fa/               Persian gettext catalogue (.po/.mo)
├── scripts/                 build_wheels, offline check, smoke test, update_ir_ranges.py, common
├── docs/                    this guide, Persian guide, progress log
├── wheels/                  offline wheels (if committed/downloaded)
├── install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
├── requirements.txt
├── manage.py
├── db.sqlite3               runtime data (git-ignored)
└── media/                   uploaded invoices (git-ignored)
```

Key files:

| File | Responsibility |
|---|---|
| `config/settings.py` | env loader, apps, middleware, i18n, static/media, security |
| `config/urls.py` | URL map, protected media, health, language toggle |
| `core/middleware.py` | default language, idle timeout, Permissions-Policy |
| `core/jalali.py` | Jalali ranges, parsing, local formatting |
| `core/jalali_utils.py` | digits, Jalali/Gregorian conversion, input text |
| `core/jalali_form_fields.py` | Jalali date/time form fields and widgets |
| `core/templatetags/jalali_extras.py` | template filters (`jdate`, `money`, `fa`, ...) |
| `static/js/jalali_picker.js` | date picker for Jalali/Gregorian fields |
| `static/js/clock_picker.js` | circular time picker |
| `static/js/header_clock.js` | live header clock |
| `static/js/theme.js` | light/dark theme toggle |
| `static/js/profile_menu.js` | header profile dropdown (user name + logout) |
| `static/service_worker.js` | PWA cache (bump `CACHE_VERSION` on deploy) |

---

## 7. Configuration

Settings are read from `.env` in the project root. The loader is built into
`config/settings.py`; no `python-dotenv` dependency is required.

| Variable | Default | Notes |
|---|---|---|
| `DEBUG` | `1` | `install.sh` writes `0` |
| `SECRET_KEY` | dev fallback | always set a random value in production |
| `ALLOWED_HOSTS` | `*` when DEBUG | comma-separated |
| `CSRF_TRUSTED_ORIGINS` | empty | full origins, e.g. `http://10.0.0.5:8002` |
| `PORT` | `8002` | used by scripts; gunicorn also receives it |
| `SITE_TIMEZONE` | `Asia/Tehran` | Django `TIME_ZONE` |
| `IDLE_TIMEOUT_SECONDS` | `900` | server-side idle logout |
| `HTTPS` | `0` | enables secure cookies, HSTS, SSL redirect |
| `TRUST_PROXY` | `0` | when `1`, the first valid `X-Forwarded-For` IP is used for country lookup |
| `GEOIP_MODE` | `local` | `local` = bundled CIDR lookup; `off` = always use the default language |
| `ADMIN_USERNAME` | `admin` | used by `ensure_admin` |
| `ADMIN_PASSWORD` | `admin+123456` | used by `ensure_admin` |
| `ADMIN_EMAIL` | `admin@example.com` | used by `ensure_admin` |

Database and media stay inside the project directory. Back up both before
upgrades. The database stores Gregorian dates/times; Jalali is a presentation
and input concern.

---

## 8. Architecture

### Request flow

```text
SecurityMiddleware
SessionMiddleware
LocaleMiddleware              -> reads django_language cookie
GeoLanguageFallbackMiddleware-> no cookie: Iran/private IP fa, else en; stored in cookie
Common / CSRF
AuthenticationMiddleware
LoginRequiredMiddleware
IdleTimeoutMiddleware         -> logout after IDLE_TIMEOUT_SECONDS
Messages / Clickjacking
PermissionsPolicyMiddleware   -> microphone=(self)
```

`IdleTimeoutMiddleware` never refreshes the timer for `/api/reminders/`; an open
dashboard tab therefore cannot keep the session alive. Expired AJAX calls get
`401 {"detail": "session_expired"}`; the dashboard JS redirects to login.

### Apps and data model

| App | Models |
|---|---|
| `expenses` | `Category`, `Expense`, `Income`, `Invoice`, `InvoiceLine` |
| `vehicles` | `Vehicle`, `CarExpense`, `MaintenanceType`, `MaintenanceSchedule` |
| `dashboard` | `DashboardSetting` |
| `core` | no database models; Jalali/i18n/middleware/widgets |

`Expense` and `Income` order by `-date, -time, -id`. `CarExpense.save()` updates
the maintenance schedule through `vehicles.services.update_schedule_for_expense`.
Invoice conversion is idempotent and runs in a transaction.

### URL map

| Path | View |
|---|---|
| `/` | dashboard |
| `/expenses/`, `/expenses/add/`, `/expenses/<pk>/edit/`, `/expenses/<pk>/delete/` | expenses |
| `/incomes/add/`, `/incomes/<pk>/delete/` | income |
| `/invoices/upload/`, `/invoices/<pk>/review/` | invoice/OCR |
| `/cars/...`, `/vehicles/...` | vehicles and car expenses |
| `/settings/` | dashboard settings |
| `/api/reminders/` | JSON reminder count |
| `/accounts/login/`, `/accounts/logout/` | Django auth |
| `/admin/` | Django admin |
| `/health`, `/health/?deep=1` | health check |
| `/i18n/toggle/` | language switch |
| `/media/<path>` | authenticated media |
| `/service-worker.js` | PWA service worker with root scope |
| `/offline/` | offline page |

---

## 9. Internationalization and calendars

### Persian and English

- Supported languages: `fa` (RTL) and `en` (LTR).
- UI strings use `{% translate %}` / `gettext`; JavaScript strings must be
  injected from the server, not hardcoded.
- The language switch is `core.views.language_toggle`, which flips the
  `django_language` cookie and redirects back to the current page.
- On the first visit (no cookie), language is chosen from the visitor IP and
  stored in the standard cookie: public Iranian or private/loopback IPs → `fa`;
  public non-Iranian IPs → `en`; errors/missing file → `fa`. No network request
  is made on the request path; `data/ir_ip_ranges.txt` is parsed and cached in
  memory. `TRUST_PROXY=1` enables `X-Forwarded-For` (first valid IP). An explicit
  user choice (existing cookie) always wins. Refresh the list optionally/online
  with `python3 scripts/update_ir_ranges.py`.
- Persian translations live in `locale/fa/LC_MESSAGES/django.po` and `.mo`.
  The `.mo` file is committed so offline installs do not need `gettext`.
- Adding a string: wrap it with `{% translate "..." %}` or `gettext`, add the
  msgid to the `.po` file, compile with `python manage.py compilemessages`,
  and commit both `.po` and `.mo`. The project also ships
  `scripts/build_translations.py` for its custom catalogue build.

### Jalali / Gregorian

- The database stores Gregorian dates and times (`USE_TZ=True`, `TIME_ZONE`
  from `SITE_TIMEZONE`, normally `Asia/Tehran`).
- Persian UI derives Jalali values from the stored Gregorian value.
- `core/jalali.py` provides month ranges and soft parsing.
- `core/jalali_utils.py` provides conversion, Persian digits and localized
  formatting.
- `core/templatetags/jalali_extras.py` exposes `jdate`, `jtime`, `money`,
  `fa`, `en`, etc. to templates.
- Form fields in `core/jalali_form_fields.py` parse both Persian and Latin
  digits and accept `YYYY/MM/DD HH:MM` input.

Guidelines:

1. Never store Jalali strings in the database.
2. Format only at the boundary (templates, JSON, forms).
3. When filtering by a Jalali day, convert to a Gregorian range in
   `Asia/Tehran` before querying.
4. Normalize Persian/Arabic digits before `int()`/`Decimal()`.

### Numbers

- Persian: `۰۱۲۳۴۵۶۷۸۹`, thousands `٬`, decimal `٫`.
- English: `0123456789`, thousands `,`, decimal `.`.
- Input should accept both digit sets; output must follow the active language.

---

## 10. UI systems

### Theme

`static/css/theme.css` defines CSS variables for light and dark palettes.
`static/js/theme.js` toggles `data-theme` on `<html>`, stores the choice in
`localStorage`, and updates the icon state. An inline script in `base.html`
and `login.html` applies the theme before CSS to avoid a flash.

When adding a component:

- Use `var(--...)` colors only; no hardcoded hex values.
- Check hover, focus, disabled and selected states in both themes.
- Keep contrast at WCAG AA.
- Charts and pickers use the same variables.

### Header clock

`static/js/header_clock.js` updates `#clock-date` / `#clock-time` every second.
It uses the site timezone (`Asia/Tehran`) and switches between Jalali/Persian
digits and Gregorian/Latin digits based on the active language. The widget is
included in `base.html`, `login.html`, the offline page and the admin override.

### Date/time pickers

Current implementation:

- `static/js/jalali_picker.js` + `jalali_picker.css` for date inputs.
- `static/js/clock_picker.js` + `clock_picker.css` for time inputs.
- `core/jalali_form_fields.py` renders the input classes and data attributes.
- All date/time form fields should use these widgets, not native
  `type="date"` / `type="time"` in Persian mode.

Planned (see `TASK.md`): one component with `date`, `time` and `datetime`
modes, combined panel, HandyControl-inspired layout, `data-picker` API.

When adding a field:

```python
from core.jalali_form_fields import JalaliDateField, JalaliTimeField

class MyForm(forms.Form):
    date = JalaliDateField(label=_("Date"))
    time = JalaliTimeField(label=_("Time"), required=False)
```

### Tables and filters

Current list pages use simple GET filters (month/year, category, text search)
implemented in the app views. There is no generic Excel-like column filter yet.

To add a filter safely:

1. Parse the query parameter with `_param_int` or a whitelist.
2. Validate field names and lookups; never interpolate them into raw SQL.
3. Apply `QuerySet.filter()`/`Q()` and keep pagination parameters.
4. Localize labels and values; convert Jalali dates to Gregorian ranges.
5. Preserve the filter state in the template's pagination links.

The roadmap adds a reusable server-side column filter with a popover, value
checklist, counts, date/time pickers and a clear-all button.

### PWA and offline assets

- `static/service_worker.js` is served from `/service-worker.js` with
  `Service-Worker-Allowed: /`.
- `CACHE_VERSION` must be incremented whenever static files change.
- `/health`, `/api/*` and `/admin/*` are never cached.
- `static/manifest.json` and icons are local; no CDN.
- `scripts/check_offline_assets.sh` fails on external asset URLs.
- In development (`DEBUG=1`) the service worker is not registered, so changes
  are visible immediately.

---

## 11. Authentication, session and logout

- Login uses `core.forms.LoginForm` (localized labels, placeholders and concise
  error messages) on `/accounts/login/`; the template adds a brand header,
  password visibility toggle, Caps Lock hint and a session-timeout notice.
  The welcome text is not shown on the login page; it appears at the top of the
  dashboard (`.dashboard-welcome`) as "user name, welcome back" and the old
  subtitle "Sign in to record your expenses and incomes." was removed.
- Logout is a **POST** form with CSRF inside the header profile dropdown (next
  to the language toggle); the menu shows the user name (full name or username)
  and the logout action, and closes on outside click, Escape or scroll.
- `LoginRequiredMiddleware` protects all app pages by default. Public
  exceptions are login, health, the service worker, offline page and the
  language toggle.
- `IdleTimeoutMiddleware` uses `last_activity` in the session and logs out
  after `IDLE_TIMEOUT_SECONDS` (default 900). Background polling does not
  refresh the timer.
- `SESSION_EXPIRE_AT_BROWSER_CLOSE=True`; cookies are `HttpOnly` and
  `SameSite=Lax`.
- Uploaded media is served only to authenticated users through
  `core.views.protected_media`.

For password policy, the project keeps Django's minimum-length validator. The
default `admin+123456` is intentional for first install; change it after login.

---

## 12. Testing

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity=2
python manage.py collectstatic --noinput
bash -n install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
./scripts/check_offline_assets.sh
./scripts/smoke_test.sh
```

Test modules live in `core/tests.py`, `expenses/tests.py`, `vehicles/tests.py`
and `dashboard/tests.py`. Add regression tests for:

- Jalali parsing, leap years and timezone boundaries.
- Idle timeout behavior (use `override_settings(IDLE_TIMEOUT_SECONDS=1)`).
- Language switching and localized digits.
- Filter validation (invalid field names must be ignored/rejected).
- Invoice conversion idempotency.
- Maintenance schedule updates.

For UI behavior, at minimum verify both languages and both themes manually on
desktop and mobile. If you add Playwright later, keep it optional so offline
installs do not need a browser runtime.

---

## 13. Deployment notes

### systemd

`install.sh` writes `/etc/systemd/system/expense.service`:

```ini
[Service]
User=<app-user>
WorkingDirectory=/path/to/expense
EnvironmentFile=/path/to/expense/.env
ExecStart=/path/to/expense/.venv/bin/gunicorn config.wsgi:application \
  --bind 0.0.0.0:8002 --workers 3 --timeout 120
Restart=always
```

Commands:

```bash
sudo systemctl status expense
sudo systemctl restart expense
sudo journalctl -u expense -n 100 --no-pager
```

### Reverse proxy / HTTPS

The app works without nginx on port 8002. For a public VPS, put nginx or
Caddy in front, terminate TLS, and set `HTTPS=1` in `.env` (secure cookies,
HSTS, SSL redirect). Set `CSRF_TRUSTED_ORIGINS` to the public origin.

### Backups

```bash
# manual
cp db.sqlite3 "db.sqlite3.$(date +%Y%m%d-%H%M%S).bak"
tar czf media-$(date +%Y%m%d).tgz media/

# restore
cp backups/<timestamp>/db.sqlite3 ./db.sqlite3
cp -a backups/<timestamp>/media/. ./media/
```

SQLite is fine for a single user. Do not run many gunicorn workers with heavy
concurrent writes; increase workers only after measuring. For multi-user use,
migrate to PostgreSQL in a separate task.

### Multi-architecture wheels

`scripts/build_wheels.sh` downloads wheels for the current platform. To build
for another target:

```bash
python3 -m pip download -r requirements.txt -d wheels/aarch64 \
  --only-binary=:all: --platform manylinux2014_aarch64 \
  --python-version 3.12 --implementation cp --abi cp312
```

Place wheels under `wheels/` or `wheels/<tag>/`; `install.sh` adds every
subdirectory as `--find-links`. Do not hardcode wheel filenames.

---

## 14. Updating and releasing

1. Pull the new code: `./update.sh` (backup + pull + migrate + restart) or
   `git pull --ff-only`.
2. Install dependency changes: `install.sh` does this on full install;
   `update.sh` runs the same offline-first pip logic.
3. Apply migrations: `python manage.py migrate`.
4. Rebuild static: `python manage.py collectstatic --noinput`.
5. Bump `APP_VERSION` in `.env` or settings and `CACHE_VERSION` in
   `static/service_worker.js` whenever static assets change.
6. Run the test suite and `scripts/smoke_test.sh`.
7. Commit with Conventional Commits, tag releases (`v1.0.0`), push `main` and
   the tag.

`install.sh` recreates `.venv`; `update.sh` keeps it. If dependencies or the
virtualenv are broken, run `sudo ./install.sh` again; the database and media
are preserved.

---

## 15. Extension recipes

### Add a page

1. Create a view in the relevant app (`app/views.py`).
2. Add a URL in `app/urls.py`; include the app URLs from `config/urls.py`.
3. Add a template under `templates/<app>/`.
4. Extend `base.html`; add a nav item only if the page is user-facing.
5. Add tests and run `manage.py check`.

### Add a model

1. Define it in `app/models.py` with `verbose_name`/`verbose_name_plural`
   translated via `gettext_lazy`.
2. Run `makemigrations` and `migrate`.
3. Register it in `app/admin.py` if it should be editable in Django admin.
4. Add forms/views/templates and tests.
5. Back up the database before deploying the migration.

### Add a translated string

1. Add `{% translate "English source" %}` or `gettext("English source")`.
2. Add the Persian msgid/msgstr to `locale/fa/LC_MESSAGES/django.po`.
3. Compile and commit `.po` + `.mo`.
4. Verify both FA and EN pages; no untranslated fallback.

### Add a date/time field

1. Use `JalaliDateField` / `JalaliTimeField` (or the planned unified field).
2. Render the field normally in the form template.
3. Confirm the picker opens in the active language and stores an ISO value.
4. Convert to `Asia/Tehran` boundaries when filtering.

### Add a filter

1. Add the query parameter and validation in the view.
2. Apply it to the queryset and keep existing filters.
3. Preserve it in pagination/sort links.
4. Add a test with a valid and an invalid field name.

### Add an API endpoint

1. Add the view with `@require_GET`/`@require_POST` and authentication.
2. Return `JsonResponse`; return `401` for expired sessions.
3. Add it to `app/urls.py`.
4. Exclude private endpoints from the service worker cache.

---

## 16. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| `DisallowedHost` / HTTP 400 | Add the host/IP to `ALLOWED_HOSTS` in `.env`, restart |
| Login page loads without CSS | Run `collectstatic`; check `STATIC_ROOT`; in DEBUG ensure staticfiles app is active |
| 502/connection refused | `systemctl status expense`; check `logs/error.log`; confirm port 8002 |
| `pip install` fails offline | Build wheels for the same Python/OS/arch (`scripts/build_wheels.sh`) |
| Invoice OCR does nothing | Tesseract or `fas` data is missing; app stays pending by design |
| Icons/fonts broken offline | External URL slipped in; run `scripts/check_offline_assets.sh` |
| Session logs out too early | Check `IDLE_TIMEOUT_SECONDS`; background polling must not refresh it |
| `CSRF verification failed` | Set `CSRF_TRUSTED_ORIGINS` for the exact scheme/host/port |
| Static changes not visible | Bump `APP_VERSION`/`CACHE_VERSION`; hard-refresh or clear service worker |
| `ensure_admin` resets password | Expected on install; use `--no-reset` when calling it manually |
| Media 404/403 | User must be logged in; URL must be under `/media/`; file must exist |

---

## 17. Security checklist

- [ ] `.env` is not committed and is `chmod 600`.
- [ ] `DEBUG=0` in production.
- [ ] `SECRET_KEY` is random and unique.
- [ ] `ALLOWED_HOSTS` is explicit (avoid `*` on public servers).
- [ ] `CSRF_TRUSTED_ORIGINS` matches the real origin.
- [ ] HTTPS enabled (`HTTPS=1`) behind a TLS proxy.
- [ ] Media requires authentication.
- [ ] Logout is POST + CSRF.
- [ ] Backups are stored outside the repository and tested.
- [ ] Default admin password changed after first login.

---

## 18. Roadmap and source of truth

`TASK.md` (Persian) contains the full acceptance specification: 23 numbered
requirements, implementation phases, acceptance checklist, and the release
workflow. Read it before large changes. `docs/PROGRESS.md` is the living
checklist and evidence log.

If a change conflicts with `TASK.md`, stop and resolve the conflict explicitly;
do not silently drop a requirement.

---

## 19. Contributing conventions

- Keep changes consistent with the existing app structure and naming.
- Prefer small, focused commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
- Never force-push or rewrite shared history.
- Never commit `.env`, `db.sqlite3`, `media/`, `logs/`, `backups/` or `.venv/`.
- Do not add a CDN or an external font/icon dependency.
- Test in both languages and both themes when touching UI.
- Update this guide and `docs/DEVELOPER_GUIDE.fa.md` when behavior changes.

