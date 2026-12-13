"""نودل‌های خودرو، هزینهٔ خودرو و برنامهٔ نگهداری."""
from django.db import models
from django.utils.translation import gettext_lazy as _


class Vehicle(models.Model):
    name = models.CharField(_("Vehicle name"), max_length=100, unique=True)
    plate = models.CharField(_("Plate number"), max_length=30, blank=True)
    note = models.TextField(_("Note"), blank=True)

    class Meta:
        verbose_name = _("Vehicle")
        verbose_name_plural = _("Vehicles")

    def __str__(self):
        return self.name


class CarExpense(models.Model):
    class Category(models.TextChoices):
        FUEL = "fuel", _("Fuel")
        OIL = "oil", _("Oil")
        BATTERY = "battery", _("Battery")
        TIRES = "tires", _("Tires")
        TIMING_BELT = "timing_belt", _("Timing belt")
        SERVICE = "service", _("Service")
        REPAIR = "repair", _("Repair")
        INSURANCE = "insurance", _("Insurance")
        OTHER = "other", _("Other")

    # نگاشت دسته → نوع نگهداری (به‌روزرسانی خودکار برنامه — ویژگی D)
    MAINTENANCE_MAP = {
        Category.OIL: "تعویض روغن",
        Category.BATTERY: "باتری",
        Category.TIRES: "لاستیک",
        Category.TIMING_BELT: "تسمه تایم",
        Category.SERVICE: "سرویس",
    }

    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="expenses", verbose_name=_("Vehicle")
    )
    date = models.DateField(_("Date"))
    time = models.TimeField(_("Time"), null=True, blank=True)
    category = models.CharField(
        _("Type"), max_length=15, choices=Category.choices, default=Category.OTHER
    )
    item_name = models.CharField(_("Description"), max_length=200)
    amount = models.BigIntegerField(_("Amount"))
    odometer = models.PositiveBigIntegerField(_("Odometer (km)"), null=True, blank=True)
    note = models.TextField(_("Note"), blank=True)

    class Meta:
        verbose_name = _("Car expense")
        verbose_name_plural = _("Car expenses")
        ordering = ["-date", "-time", "-id"]

    def __str__(self):
        return f"{self.item_name} — {self.vehicle}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        from vehicles.services import update_schedule_for_expense

        update_schedule_for_expense(self)


class MaintenanceType(models.Model):
    name = models.CharField(_("Type name"), max_length=100, unique=True)
    default_interval_days = models.PositiveIntegerField(_("Default interval (days)"))

    class Meta:
        verbose_name = _("Maintenance type")
        verbose_name_plural = _("Maintenance types")

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        previous_interval = None
        if self.pk and self._state.adding is False:
            previous_interval = (
                type(self)
                .objects.filter(pk=self.pk)
                .values_list("default_interval_days", flat=True)
                .first()
            )
        super().save(*args, **kwargs)
        if previous_interval is not None and previous_interval != self.default_interval_days:
            from .services import reschedule_for_type

            reschedule_for_type(self, self.default_interval_days)


class MaintenanceSchedule(models.Model):
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.CASCADE, related_name="schedules", verbose_name=_("Vehicle")
    )
    type = models.ForeignKey(
        MaintenanceType, on_delete=models.PROTECT, verbose_name=_("Maintenance type")
    )
    last_done_date = models.DateField(_("Last done"))
    next_due_date = models.DateField(_("Next due"))
    interval_days = models.PositiveIntegerField(_("Interval (days)"))
    done = models.BooleanField(_("Done"), default=False)
    show_on_dashboard = models.BooleanField(_("Show on dashboard"), default=True)

    class Meta:
        verbose_name = _("Maintenance schedule")
        verbose_name_plural = _("Maintenance schedules")
        constraints = [
            models.UniqueConstraint(fields=["vehicle", "type"], name="unique_vehicle_type")
        ]

    def __str__(self):
        return f"{self.vehicle} — {self.type}"
