from django.contrib.auth.models import User
from django.test import TestCase

from expenses.models import Category


class DashboardPages(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("u1", password="pw!!123")

    def test_dashboard_requires_login(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)

    def test_dashboard_ok(self):
        self.client.force_login(self.user)
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "داشبورد")

    def test_reminders_api(self):
        self.client.force_login(self.user)
        response = self.client.get("/api/reminders/")
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"count": 0, "items": []})


class SettingsActions(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("u2", password="pw!!123")

    def test_add_and_delete_category(self):
        self.client.force_login(self.user)
        response = self.client.post(
            "/settings/", {"section": "category", "action": "add", "name": "سرگرم"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, "/settings/")
        self.assertTrue(Category.objects.filter(name="سرگرم").exists())
        category = Category.objects.get(name="سرگرم")
        response = self.client.post(
            "/settings/", {"section": "category", "action": "delete", "pk": category.pk, "name": "سرگرم"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Category.objects.filter(name="سرگرم").exists())
