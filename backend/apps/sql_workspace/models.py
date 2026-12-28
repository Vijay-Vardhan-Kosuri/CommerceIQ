from django.conf import settings
from django.db import models

from apps.businesses.models import BusinessScopedModel


class SavedQuery(BusinessScopedModel):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_queries"
    )
    name = models.CharField(max_length=180)
    description = models.TextField(blank=True, default="")
    sql_text = models.TextField()
    is_shared = models.BooleanField(default=True)

    class Meta:
        db_table = "saved_queries"
        ordering = ["-updated_at"]


class QueryExecutionLog(BusinessScopedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="sql_logs"
    )
    sql_text = models.TextField()
    status = models.CharField(max_length=20, default="success")
    row_count = models.PositiveIntegerField(default=0)
    execution_time_ms = models.FloatField(default=0.0)
    error_message = models.TextField(blank=True, default="")

    class Meta:
        db_table = "query_execution_logs"
        ordering = ["-created_at"]
