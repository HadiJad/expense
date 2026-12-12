import jdatetime
from django.contrib.auth.models import User
from django.test import TestCase

from expenses.models import Category, Expense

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
