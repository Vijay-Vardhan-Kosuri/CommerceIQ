from django.conf import settings
from django.db import models

from apps.businesses.models import BusinessScopedModel


class Report(BusinessScopedModel):
    class ReportType(models.TextChoices):
        SALES = "sales", "Sales Report"
        PRODUCT = "product", "Product Report"
        CUSTOMER = "customer", "Customer Report"
        INVENTORY = "inventory", "Inventory Report"
        REVENUE = "revenue", "Revenue Report"
        FORECAST = "forecast", "Forecast Report"
        CUSTOM = "custom", "Custom Analytical Report"

    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=40, choices=ReportType.choices, default=ReportType.SALES)
    description = models.TextField(blank=True, default="")
    filters_json = models.JSONField(default=dict, blank=True)
    payload_json = models.JSONField(default=dict, blank=True)
    is_published = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = "reports"
        ordering = ["-created_at"]


class ReportSchedule(BusinessScopedModel):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="schedules")
    frequency = models.CharField(max_length=24, default="weekly")
    export_format = models.CharField(max_length=16, default="pdf")
    recipients_json = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    last_run_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "report_schedules"
        ordering = ["-created_at"]
