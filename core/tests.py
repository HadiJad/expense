from datetime import date, datetime, time, timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.utils import timezone

from core.jalali import fa_money, fa_num, jalali_parts, parse_amount, parse_jalali, parse_jalali_soft, parse_time_text
from core.jalali_form_fields import JalaliDateField, JalaliDateTimeField
from core.jalali_utils import jalali_input_date


class JalaliTests(TestCase):
    """کیت جلالی: پارس/فرمت/اعداد فارسی."""

    def test_parse_jalali(self):
        self.assertEqual(parse_jalali("۱۴۰۴/۰۵/۱۴"), date(2025, 8, 5))
        self.assertEqual(parse_jalali("1404/05/14"), date(2025, 8, 5))
        self.assertIsNone(parse_jalali_soft("چرند"))

    def test_format_roundtrip(self):
        self.assertEqual(jalali_input_date(date(2025, 8, 5)), "۱۴۰۴/۰۵/۱۴")
        parts = jalali_parts(date(2025, 8, 5))
        self.assertEqual(parts, (1404, 5))

    def test_persian_numbers(self):
        # fa_num فقط ارقام را فارسی می‌کند؛ جداکنندهٔ سه‌رقمی ویژهٔ fa_money است.
        self.assertEqual(fa_num(1200000), "۱۲۰۰۰۰۰")
        self.assertEqual(fa_money(1200000), "۱٬۲۰۰٬۰۰۰")
        self.assertEqual(parse_amount("۱۲۰٬۰۰۰"), 120000)


class JalaliRoundTripTests(TestCase):
    """رفت‌وبرگشت کامل: ورودی شمسی کاربر → DB میلادی → نمایش شمسی."""

    def test_field_parses_digits_and_separators(self):
        # ۱۴۰۳/۰۸/۱۵ با ارقام فارسی و جداکنندهٔ «.» → date میلادی
        self.assertEqual(JalaliDateField().clean("۱۴۰۳.۰۸.۱۵"), date(2024, 11, 5))
        self.assertEqual(JalaliDateField().clean("1403-08-15"), date(2024, 11, 5))
        # ارقام عربی OCR هم پوشانده می‌شود
        self.assertEqual(parse_time_text("١٤:٣٠"), time(14, 30))

    def test_round_trip_1403_08_15_1430(self):
        """۱۴۰۳/۰۸/۱۵ ۱۴:۳۰ (تایپ کاربر) → 2024-11-05 14:30 (DB) → نمایش شمسی."""
        from expenses.forms import ExpenseForm
        from expenses.models import Category, Expense

        cat = Category.objects.create(name="تست")
        # ورودی واقعی کاربر فارسی: ارقام فارسی + جداکنندهٔ «-»
        form = ExpenseForm(data={
            "date": "۱۴۰۳-۰۸-۱۵",
            "time": "۱۴:۳۰",
            "category": cat.pk,
            "item_name": "رفت‌وبرگشت",
            "unit_price": "۱٬۰۰۰",
        })
        self.assertTrue(form.is_valid(), form.errors)
        expense = form.save()

        # DB همیشه میلادی است:
        expense.refresh_from_db()
        self.assertEqual(expense.date, date(2024, 11, 5))
        self.assertEqual(expense.time, time(14, 30))

        # نمایش سمت UI دوباره شمسی:
        self.assertEqual(jalali_input_date(expense.date), "۱۴۰۳/۰۸/۱۵")
        self.assertEqual(parse_jalali("1403/08/15"), date(2024, 11, 5))
        self.assertEqual(parse_time_text("14:30"), time(14, 30))

    def test_datetime_roundtrip_admin_field(self):
        """فیلد ادمین DateTime: «۱۴۰۳/۰۸/۱۵ ۱۴:۳۰» → aware datetime میلادی."""
        from core.jalali_admin import JalaliTimeField

        dt = JalaliDateTimeField().clean("۱۴۰۳/۰۸/۱۵ ۱۴:۳۰")
        self.assertEqual(timezone.localtime(dt).replace(tzinfo=None), datetime(2024, 11, 5, 14, 30))
        self.assertEqual(JalaliDateField().clean("۱۴۰۳/۰۸/۱۵"), date(2024, 11, 5))
        self.assertEqual(JalaliTimeField().clean("۱۴:۳۰"), time(14, 30))


class HealthEndpointTests(TestCase):
    """/health — سبک، بدون auth، با حالت deep."""

    def test_health_ok(self):
        resp = self.client.get("/health")  # دقیقاً بدون اسلش
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Content-Type"], "application/json")
        self.assertEqual(resp.json(), {"status": "ok"})

    def test_health_deep_ok(self):
        resp = self.client.get("/health?deep=1")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "ok", "db": "ok"})

    def test_health_deep_db_down_returns_503(self):
        from unittest.mock import patch

        from django.db import OperationalError, connection

        with patch.object(connection, "ensure_connection", side_effect=OperationalError("db unreachable")):
            resp = self.client.get("/health?deep=1")
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(resp.json()["status"], "error")


class JalaliAdminSmokeTests(TestCase):
    """ادمین: ورودی شمسی (فرم) و نمایش شمسی (لیست)."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser("admin", password="pw!!12345")

    def test_add_form_uses_jalali_widget(self):
        self.client.force_login(self.admin)
        resp = self.client.get("/admin/expenses/expense/add/")
        self.assertEqual(resp.status_code, 200)
        body = resp.content.decode()
        self.assertIn("jalali-input", body)     # ویجت شمسی مرجع روی DateField ادمین
        self.assertIn("jalali_picker.js", body)  # پیکر مرجع در ادمین لود می‌شود

    def test_changelist_shows_jalali_dates(self):
        from expenses.models import Category, Expense

        cat = Category.objects.create(name="تست")
        Expense.objects.create(date=date(2024, 11, 5), time=time(14, 30), category=cat,
                               item_name="دودی", qty=1, unit_price=1000, total=1000)
        self.client.force_login(self.admin)
        resp = self.client.get("/admin/expenses/expense/")
        body = resp.content.decode()
        self.assertIn("۱۴۰۳/۰۸/۱۵", body)  # نمایش لیست = شمسی
        self.assertIn("۱۴:۳۰", body)       # ساعت با ارقام فارسی (jtime)


class InvoiceModelTests(TestCase):
    """مدل فاکتور: تبدیل ردیف‌ها به هزینه."""

    def setUp(self):
        self.user = User.objects.create_user("inv", password="pw!!123")

    def test_expense_total_placeholder(self):
        from expenses.models import Expense

        category = getattr(self, "category", None)
        expense = Expense.objects.create(
            date=date(2025, 8, 5),
            time=time(10, 30),
            category=category,
            item_name="تست",
            qty=2,
            unit_price=1500,
            total=3000,
        )
        self.assertEqual(expense.total, 3000)


class IdleTimeoutTests(TestCase):
    """IdleTimeoutMiddleware: logout after inactivity, 401 for API polling."""

    def setUp(self):
        self.user = User.objects.create_user("idle-user", password="pw!!123")

    def _age_session(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get("/").status_code, 200)
        session = self.client.session
        session["last_activity"] = (
            timezone.now() - timedelta(seconds=901)
        ).isoformat()
        session.save()

    def test_page_redirects_to_login_after_idle(self):
        self._age_session()
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_api_returns_401_after_idle(self):
        self._age_session()
        response = self.client.get("/api/reminders/")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "session_expired")


class LoginPageTests(TestCase):
    """صفحهٔ ورود: رابط کاربرپسند و پیام/راهنمای هم‌زبان."""

    def test_login_page_persian_strings(self):
        resp = self.client.get("/accounts/login/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "نام کاربری خود را وارد کنید")
        self.assertContains(resp, "گذرواژهٔ خود را وارد کنید")
        self.assertNotContains(resp, "برای ثبت هزینه‌ها و درآمدها وارد شوید.")
        self.assertContains(resp, 'title="تغییر زبان"')
        self.assertContains(resp, "نمایش گذرواژه")
        self.assertContains(resp, "کلید Caps Lock روشن است.")

    def test_login_page_english_strings(self):
        self.client.cookies["django_language"] = "en"
        resp = self.client.get("/accounts/login/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Enter your username")
        self.assertContains(resp, "Enter your password")
        self.assertNotContains(resp, "Sign in to record your expenses and incomes.")
        self.assertContains(resp, 'title="Change language"')
        self.assertContains(resp, "Show password")

    def test_invalid_login_error_follows_language(self):
        resp = self.client.post("/accounts/login/", {"username": "", "password": ""})
        self.assertContains(resp, "این فیلد لازم است.")

        resp = self.client.post(
            "/accounts/login/", {"username": "nobody", "password": "wrong"}
        )
        self.assertContains(resp, "نام کاربری یا گذرواژه نادرست است.")

        self.client.cookies["django_language"] = "en"
        resp = self.client.post(
            "/accounts/login/", {"username": "nobody", "password": "wrong"}
        )
        self.assertContains(resp, "Username or password is incorrect.")

    def test_timeout_notice_and_next_target(self):
        resp = self.client.get("/accounts/login/?timeout=1&next=/expenses/")
        self.assertContains(resp, "نشست شما منقضی شده است")
        self.assertContains(resp, 'name="next" value="/expenses/"')

    def test_valid_login_redirects(self):
        User.objects.create_user("loginuser", password="pw!!123")
        resp = self.client.post(
            "/accounts/login/", {"username": "loginuser", "password": "pw!!123"}
        )
        self.assertEqual(resp.status_code, 302)

    def test_login_page_has_no_clock_or_welcome_text(self):
        resp = self.client.get("/accounts/login/")
        self.assertNotContains(resp, 'id="live-clock"')
        self.assertNotContains(resp, "header_clock.js")
        self.assertNotContains(resp, 'class="auth-intro"')
        self.assertNotContains(resp, "خوش آمدید")
        self.assertNotContains(resp, "برای ثبت هزینه‌ها و درآمدها وارد شوید.")
        self.assertNotContains(resp, "Welcome back")
        self.assertNotContains(resp, "Sign in to record your expenses and incomes.")

        self.client.cookies["django_language"] = "en"
        resp = self.client.get("/accounts/login/")
        self.assertNotContains(resp, "خوش آمدید")
        self.assertNotContains(resp, "Welcome back")


class DashboardWelcomeTests(TestCase):
    """متن خوش‌آمدید از صفحهٔ ورود به بالای داشبورد منتقل شده است."""

    def setUp(self):
        self.user = User.objects.create_user("dash-user", password="pw!!123")
        self.client.force_login(self.user)

    def test_dashboard_shows_persian_welcome_text_with_username(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "dash-user، خوش آمدید")
        self.assertNotContains(resp, "برای ثبت هزینه‌ها و درآمدها وارد شوید.")
        self.assertContains(resp, 'class="dashboard-welcome"')

    def test_dashboard_shows_english_welcome_text_with_username(self):
        self.client.cookies["django_language"] = "en"
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Welcome back, dash-user")
        self.assertNotContains(resp, "Sign in to record your expenses and incomes.")

    def test_dashboard_uses_full_name_when_available(self):
        self.user.first_name = "هادی"
        self.user.save()
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "هادی، خوش آمدید")

    def test_header_profile_menu_sits_next_to_language_toggle(self):
        resp = self.client.get("/")
        body = resp.content.decode()
        self.assertEqual(resp.status_code, 200)
        lang_pos = body.index('id="lang-toggle"')
        profile_pos = body.index('id="profile-menu-toggle"')
        theme_pos = body.index('id="theme-toggle"')
        self.assertLess(lang_pos, profile_pos)
        self.assertLess(profile_pos, theme_pos)
        self.assertContains(resp, 'id="profile-menu"')
        self.assertContains(resp, 'action="/accounts/logout/"')
        self.assertContains(resp, 'class="profile-menu-item"')
        self.assertContains(resp, "dash-user")
        self.assertContains(resp, "پروفایل")
        self.assertContains(resp, "خروج")
        self.assertNotContains(resp, 'class="logout-form"')

    def test_header_profile_menu_english_labels(self):
        self.client.cookies["django_language"] = "en"
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Profile")
        self.assertContains(resp, "Logout")
        self.assertContains(resp, "dash-user")


class GeoLanguageTests(TestCase):
    """R-15: first-visit language from the visitor IP, cookie always wins."""

    def test_iran_ip_gets_persian_and_cookie_is_saved(self):
        resp = self.client.get("/accounts/login/", REMOTE_ADDR="2.144.0.1")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "نام کاربری خود را وارد کنید")
        self.assertEqual(self.client.cookies["django_language"].value, "fa")
        self.assertEqual(resp["Content-Language"], "fa")

    def test_foreign_ip_gets_english_and_cookie_is_saved(self):
        resp = self.client.get("/accounts/login/", REMOTE_ADDR="8.8.8.8")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Enter your username")
        self.assertEqual(self.client.cookies["django_language"].value, "en")
        self.assertEqual(resp["Content-Language"], "en")

    def test_first_visit_to_root_redirects_with_geo_language(self):
        # Loading the site root while logged out redirects to login; the
        # chosen IP language must survive the redirect and apply to the page.
        resp = self.client.get("/", REMOTE_ADDR="2.144.0.1", follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.client.cookies["django_language"].value, "fa")
        self.assertContains(resp, "نام کاربری خود را وارد کنید")

        self.client.cookies.clear()
        resp = self.client.get("/", REMOTE_ADDR="8.8.8.8", follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.client.cookies["django_language"].value, "en")
        self.assertContains(resp, "Enter your username")

    def test_private_and_loopback_ips_get_persian(self):
        for address in ("192.168.1.50", "10.0.0.7", "127.0.0.1", "::1"):
            with self.subTest(address=address):
                self.client.cookies.clear()
                resp = self.client.get("/accounts/login/", REMOTE_ADDR=address)
                self.assertContains(resp, "نام کاربری خود را وارد کنید")
                self.assertEqual(self.client.cookies["django_language"].value, "fa")

    def test_explicit_cookie_overrides_ip_detection(self):
        self.client.cookies["django_language"] = "en"
        resp = self.client.get("/accounts/login/", REMOTE_ADDR="2.144.0.1")
        self.assertContains(resp, "Enter your username")
        self.assertEqual(self.client.cookies["django_language"].value, "en")

        self.client.cookies["django_language"] = "fa"
        resp = self.client.get("/accounts/login/", REMOTE_ADDR="8.8.8.8")
        self.assertContains(resp, "نام کاربری خود را وارد کنید")
        self.assertEqual(self.client.cookies["django_language"].value, "fa")

    def test_forwarded_for_is_ignored_unless_proxy_is_trusted(self):
        resp = self.client.get(
            "/accounts/login/",
            REMOTE_ADDR="127.0.0.1",
            HTTP_X_FORWARDED_FOR="8.8.8.8",
        )
        self.assertContains(resp, "نام کاربری خود را وارد کنید")

        self.client.cookies.clear()
        with override_settings(TRUST_PROXY=True):
            resp = self.client.get(
                "/accounts/login/",
                REMOTE_ADDR="127.0.0.1",
                HTTP_X_FORWARDED_FOR="not-an-ip, 8.8.8.8, 2.144.0.1",
            )
        self.assertContains(resp, "Enter your username")
        self.assertEqual(self.client.cookies["django_language"].value, "en")

    def test_missing_ranges_file_and_disabled_mode_fall_back_to_persian(self):
        with patch("core.geo._networks", return_value=((), (), (), ())):
            resp = self.client.get("/accounts/login/", REMOTE_ADDR="8.8.8.8")
        self.assertContains(resp, "نام کاربری خود را وارد کنید")
        self.assertEqual(self.client.cookies["django_language"].value, "fa")

        self.client.cookies.clear()
        with override_settings(GEOIP_MODE="off"):
            resp = self.client.get("/accounts/login/", REMOTE_ADDR="8.8.8.8")
        self.assertContains(resp, "نام کاربری خود را وارد کنید")

    def test_ranges_include_ipv4_and_ipv6(self):
        from core.geo import is_iran_ip

        self.assertTrue(is_iran_ip("2.144.0.1"))
        self.assertTrue(is_iran_ip("2a14:f680::1"))
        self.assertFalse(is_iran_ip("8.8.8.8"))
        self.assertFalse(is_iran_ip("not-an-ip"))

    def test_language_toggle_uses_active_geo_language_first(self):
        # First request has no cookie: the foreign IP selects en, then the
        # toggle must switch to fa and its explicit cookie must not be
        # overwritten by the fallback middleware.
        resp = self.client.get(
            "/i18n/toggle/?next=/accounts/login/",
            REMOTE_ADDR="8.8.8.8",
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.client.cookies["django_language"].value, "fa")
        page = self.client.get("/accounts/login/", REMOTE_ADDR="8.8.8.8")
        self.assertContains(page, "نام کاربری خود را وارد کنید")
