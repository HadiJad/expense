import jdatetime
from django.contrib.auth.models import User
from django.test import TestCase

from vehicles.models import CarExpense, Vehicle

_t = jdatetime.date.today()
DATE_J = f"{_t.year:04}/{_t.month:02}/{_t.day:02}"


class VehiclesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("v1", password="pw!!123")
        cls.vehicle = Vehicle.objects.get_or_create(
            name="پژو سفید", defaults={"plate": "۱۲ب۳۴۵"}
        )[0]

    def test_views_require_login(self):
        resp = self.client.get("/vehicles/")
        self.assertEqual(resp.status_code, 302)

    def test_vehicle_create(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            "/vehicles/add/", {"name": "سمند لیمویی", "plate": "۹۸و۷۶۵", "note": ""}
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Vehicle.objects.filter(name="سمند لیمویی"))

    def test_car_expense_list(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            "/cars/add/",
            {
                "vehicle": self.vehicle.pk,
                "date": DATE_J,
                "time": "۱۲:۰۰",
                "category": "fuel",
                "item_name": "بنزین لاکچری",
                "amount": "۹۰۰٬۰۰۰",
                "odometer": "۱۲۰٬۰۰۰",
                "note": "",
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(CarExpense.objects.filter(item_name="بنزین لاکچری"))

        resp = self.client.get("/cars/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "بنزین لاکچری")
