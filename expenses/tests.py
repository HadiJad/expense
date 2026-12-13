import jdatetime
from django.contrib.auth.models import User
from django.test import TestCase

from expenses.models import Category, Expense, Income

_t = jdatetime.date.today()
DATE_J = f"{_t.year:04}/{_t.month:02}/{_t.day:02}"


class ExpensesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("e1", password="pw!!123")
        cls.category = Category.objects.get_or_create(name="خوراک")[0]

    def test_views_require_login(self):
        resp = self.client.get("/expenses/")
        self.assertEqual(resp.status_code, 302)

    def test_full_crud_flow(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            "/expenses/add/",
            {
                "date": DATE_J,
                "time": "۰۹:۳۰",
                "category": self.category.pk,
                "item_name": "خرید نان",
                "qty": "۲",
                "unit_price": "۱۲۰٬۰۰۰",
                "note": "",
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Expense.objects.filter(item_name="خرید نان"))

        resp = self.client.get("/expenses/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "خرید نان")

        pk = Expense.objects.get(item_name="خرید نان").pk
        resp = self.client.post(f"/expenses/{pk}/edit/", {"item_name": "نان بربری"})
        self.assertEqual(resp.status_code, 200)  # بازگشت فرم؛ تست اعتبار toast جدا
        resp = self.client.post(f"/expenses/{pk}/delete/", {})
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Expense.objects.filter(pk=pk).exists())


class IncomePageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("i1", password="pw!!123")

    def test_income_page_requires_login(self):
        self.assertEqual(self.client.get("/incomes/").status_code, 302)

    def test_income_page_and_create(self):
        self.client.force_login(self.user)
        resp = self.client.get("/incomes/")
        self.assertEqual(resp.status_code, 200)
        resp = self.client.post(
            "/incomes/",
            {"date": DATE_J, "time": "", "title": "حقوق ماه", "amount": "۱۰۰٬۰۰۰", "note": ""},
        )
        self.assertRedirects(resp, "/incomes/")
        self.assertTrue(Income.objects.filter(title="حقوق ماه", amount=100000).exists())

    def test_income_column_filter(self):
        self.client.force_login(self.user)
        Income.objects.create(date=_t.togregorian(), title="حقوق", amount=500)
        Income.objects.create(date=_t.togregorian(), title="فروش", amount=700)
        resp = self.client.get("/incomes/", {"f_title": "حقوق"})
        self.assertContains(resp, "حقوق")
        self.assertNotContains(resp, "فروش")
        resp = self.client.get("/incomes/", {"f_amount": "۷۰۰"})
        self.assertContains(resp, "فروش")
        self.assertNotContains(resp, "حقوق")


class ColumnFilterTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("e2", password="pw!!123")
        cls.category = Category.objects.create(name="حمل‌ونقل")

    def test_expense_column_filter(self):
        self.client.force_login(self.user)
        Expense.objects.create(
            date=_t.togregorian(), category=self.category, item_name="تاکسی",
            qty=1, unit_price=100, total=100,
        )
        Expense.objects.create(
            date=_t.togregorian(), category=self.category, item_name="مترو",
            qty=2, unit_price=100, total=200,
        )
        resp = self.client.get("/expenses/", {"f_item": "تاکسی"})
        self.assertContains(resp, "تاکسی")
        self.assertNotContains(resp, "مترو")

    def test_column_date_filter_crosses_default_month(self):
        from datetime import timedelta

        from django.utils import timezone

        self.client.force_login(self.user)
        old = timezone.localdate() - timedelta(days=40)
        Expense.objects.create(
            date=old, category=self.category, item_name="هزینهٔ ماه قبل",
            qty=1, unit_price=100, total=100,
        )
        resp = self.client.get(
            "/expenses/", {"f_date_from": old.isoformat(), "f_date_to": old.isoformat()}
        )
        self.assertContains(resp, "هزینهٔ ماه قبل")

    def test_jalali_and_gregorian_filter_inputs(self):
        self.client.force_login(self.user)
        resp = self.client.get("/expenses/")
        self.assertContains(resp, 'data-jalali-datepicker="1"')
        self.assertContains(resp, "jalali-input")
        self.client.cookies["django_language"] = "en"
        resp = self.client.get("/expenses/")
        self.assertContains(resp, 'type="date"')
        self.assertNotContains(resp, 'data-jalali-datepicker="1"')

    def test_filters_apply_automatically(self):
        self.client.force_login(self.user)
        pages = ["/expenses/", "/incomes/", "/cars/", "/", "/invoices/upload/"]
        for url in pages:
            with self.subTest(url=url):
                resp = self.client.get(url)
                self.assertContains(resp, "فیلترها به‌صورت خودکار اعمال می‌شوند.")
                self.assertNotContains(
                    resp, 'type="submit" class="btn sm">فیلتر</button>'
                )
                self.assertNotContains(
                    resp, 'type="submit" class="btn">اعمال فیلتر</button>'
                )
        resp = self.client.get("/expenses/")
        self.assertContains(resp, "data-auto-filter")

    def test_dashboard_has_no_income_form(self):
        self.client.force_login(self.user)
        resp = self.client.get("/")
        self.assertNotContains(resp, "ذخیرهٔ درآمد")
        self.assertContains(resp, "id=\"dash-filters\"")
