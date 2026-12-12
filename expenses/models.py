"""نودل‌های هزینهٔ عمومی + فاکتور → هزینه (تبدیل ایزوتروپیک) + درآمد."""
from django.db import models, transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    name = models.CharField(_("Category name"), max_length=100, unique=True)

    class Meta:
        verbose_name = _("Expense category")
        verbose_name_plural = _("Expense categories")

    def __str__(self):
        return self.name


class Invoice(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("Awaiting recognition")
        PARSED = "parsed", _("Recognized")
        CONFIRMED = "confirmed", _("Confirmed")

    image = models.ImageField(_("Invoice image"), upload_to="invoices/")
    uploaded_at = models.DateTimeField(_("Upload time"), auto_now_add=True)
    invoice_date = models.DateField(_("Invoice date"), null=True, blank=True)
    invoice_time = models.TimeField(_("Invoice time"), null=True, blank=True)
    status = models.CharField(
        _("Status"), max_length=10, choices=Status.choices, default=Status.PENDING
    )
    raw_text = models.TextField(_("Raw OCR text"), blank=True)

    class Meta:
        verbose_name = _("Invoice")
        verbose_name_plural = _("Invoices")

    def __str__(self):
        return f"Invoice #{self.pk}"

    def convert_to_expenses(self, category=None):
        """خطوط فاکتور → ردیف Expense. ایزوتروپیک: درصدها بار فراخوانی = تکرار نمی‌سازد."""
        if self.status == self.Status.CONFIRMED or Expense.objects.filter(invoice=self).exists():
            return 0
        created = 0
        today = timezone.localdate()
        with transaction.atomic():
            for line in self.lines.all():
                if line.total <= 0:
                    continue
                Expense.objects.create(
                    date=self.invoice_date or today,
                    time=self.invoice_time,
                    category=category,
                    item_name=line.item_name,
                    qty=line.qty,
                    unit_price=line.unit_price,
                    total=line.total,
                    invoice=self,
                    source=Expense.Source.OCR,
                )
                created += 1
            self.status = self.Status.CONFIRMED
            self.save(update_fields=["status"])
        return created


class InvoiceLine(models.Model):
    invoice = models.ForeignKey(
        Invoice, on_delete=models.CASCADE, related_name="lines", verbose_name=_("Invoice")
    )
    item_name = models.CharField(_("Description"), max_length=200)
    qty = models.DecimalField(_("Qty"), max_digits=7, decimal_places=2, default=1)
    unit_price = models.BigIntegerField(_("Unit price"))
    total = models.BigIntegerField(_("Total"))

    class Meta:
        verbose_name = _("Invoice line")
        verbose_name_plural = _("Invoice lines")

    def __str__(self):
        return self.item_name


class Expense(models.Model):
    class Source(models.TextChoices):
        MANUAL = "manual", _("Manual")
        OCR = "ocr", _("OCR")

    date = models.DateField(_("Date"))
    time = models.TimeField(_("Time"), null=True, blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name=_("Category"),
    )
    item_name = models.CharField(_("Expense description"), max_length=200)
    qty = models.DecimalField(_("Qty"), max_digits=7, decimal_places=2, default=1)
    unit_price = models.BigIntegerField(_("Unit price"), default=0)
    total = models.BigIntegerField(_("Total"), default=0)
    note = models.TextField(_("Note"), blank=True)
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="expenses",
        verbose_name=_("Invoice"),
    )
    source = models.CharField(
        _("Source"), max_length=10, choices=Source.choices, default=Source.MANUAL
    )

    class Meta:
        verbose_name = _("Expense")
        verbose_name_plural = _("Expenses")
        ordering = ["-date", "-time", "-id"]

    def __str__(self):
        return f"{self.item_name} ({self.date})"


class Income(models.Model):
    """درآمد — برای نمودار هزینه/درآمد داشبورد و تحلیل مالی."""

    date = models.DateField(_("Date"))
    time = models.TimeField(_("Time"), null=True, blank=True)
    title = models.CharField(_("Income source"), max_length=200)
    amount = models.BigIntegerField(_("Amount"), default=0)
    note = models.TextField(_("Note"), blank=True)

    class Meta:
        verbose_name = _("Income")
        verbose_name_plural = _("Incomes")
        ordering = ["-date", "-time", "-id"]

    def __str__(self):
        return f"{self.title} ({self.date})"
