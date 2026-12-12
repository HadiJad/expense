"""نودل تنظیمات داشبورد: خاموش/روشن کردن انواع نگهداری برای نمایش کارت‌ها."""
from django.db import models
from django.utils.translation import gettext_lazy as _

from vehicles.models import MaintenanceType


class DashboardSetting(models.Model):
    maintenance_type = models.OneToOneField(
        MaintenanceType,
        on_delete=models.CASCADE,
        related_name="dashboard_setting",
        verbose_name=_("Maintenance type"),
    )
    enabled = models.BooleanField(_("Show on dashboard"), default=True)

    class Meta:
        verbose_name = _("Dashboard setting")
        verbose_name_plural = _("Dashboard settings")

    def __str__(self):
        return f"{self.maintenance_type}: {'ON' if self.enabled else 'OFF'}"
