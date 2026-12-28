from django.conf import settings
from django.db import models

from apps.businesses.models import BusinessScopedModel


class Dataset(BusinessScopedModel):
    name = models.CharField(max_length=200)
    entity_type = models.CharField(max_length=50, default="orders")
    source_filename = models.CharField(max_length=255)
    row_count = models.PositiveIntegerField(default=0)
    columns_json = models.JSONField(default=list, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = "datasets"
        ordering = ["-created_at"]


class DataImportJob(BusinessScopedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        VALIDATED = "validated", "Validated"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        ROLLED_BACK = "rolled_back", "Rolled Back"

    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name="import_jobs")
    entity_type = models.CharField(max_length=50, default="products")
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.PENDING, db_index=True)
    total_rows = models.PositiveIntegerField(default=0)
    imported_rows = models.PositiveIntegerField(default=0)
    duplicate_rows = models.PositiveIntegerField(default=0)
    error_rows = models.PositiveIntegerField(default=0)
    errors_json = models.JSONField(default=list, blank=True)
    created_ids_json = models.JSONField(default=list, blank=True)
    triggered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = "data_import_jobs"
        ordering = ["-created_at"]
