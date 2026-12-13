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

    def test_car_column_filter(self):
        self.client.force_login(self.user)
        other = Vehicle.objects.create(name="پراید خاکستری", plate="۱۱۱")
        CarExpense.objects.create(
            vehicle=self.vehicle, date=_t.togregorian(), category="fuel",
            item_name="بنزین اول", amount=100,
        )
        CarExpense.objects.create(
            vehicle=other, date=_t.togregorian(), category="oil",
            item_name="روغن دوم", amount=200,
        )
        resp = self.client.get("/cars/", {"f_vehicle": "پراید", "f_item": "روغن"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "روغن دوم")
        self.assertNotContains(resp, "بنزین اول")


class MaintenanceIntervalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("v2", password="pw!!123")

    def test_type_interval_change_reschedules_dashboard(self):
        from datetime import timedelta

        from django.utils import timezone

        from vehicles.models import MaintenanceSchedule, MaintenanceType

        vehicle = Vehicle.objects.create(name="خودرو تست", plate="۲۲۲")
        maintenance_type = MaintenanceType.objects.create(
            name="نوع تست", default_interval_days=90
        )
        last_done = timezone.localdate()
        schedule = MaintenanceSchedule.objects.create(
            vehicle=vehicle,
            type=maintenance_type,
            last_done_date=last_done,
            next_due_date=last_done + timedelta(days=90),
            interval_days=90,
        )
        self.client.force_login(self.user)
        resp = self.client.post(
            "/settings/",
            {
                "section": "type",
                "action": "save",
                "pk": maintenance_type.pk,
                "name": maintenance_type.name,
                "interval": "30",
            },
        )
        self.assertRedirects(resp, "/settings/")
        schedule.refresh_from_db()
        self.assertEqual(schedule.interval_days, 30)
        self.assertEqual(schedule.next_due_date, last_done + timedelta(days=30))
