from django.conf import settings
from django.db import models

from apps.businesses.models import BusinessScopedModel, TimeStampedModel


class ForecastingModel(BusinessScopedModel):
    name = models.CharField(max_length=160)
    algorithm = models.CharField(max_length=60, db_index=True)
    target_type = models.CharField(max_length=60, default="daily_sales")
    version = models.PositiveIntegerField(default=1)
    artifact_path = models.CharField(max_length=512, blank=True, default="")
    metrics_json = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "forecasting_models"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} v{self.version} ({self.algorithm})"


class ForecastingRun(BusinessScopedModel):
    model = models.ForeignKey(ForecastingModel, on_delete=models.CASCADE, related_name="runs")
    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="forecast_runs",
    )
    target_type = models.CharField(max_length=60, default="daily_sales")
    target_id = models.PositiveIntegerField(null=True, blank=True)
    horizon_days = models.PositiveIntegerField(default=30)
    status = models.CharField(max_length=30, default="completed")
    train_start = models.DateField(null=True, blank=True)
    train_end = models.DateField(null=True, blank=True)
    test_start = models.DateField(null=True, blank=True)
    test_end = models.DateField(null=True, blank=True)
    mae = models.FloatField(null=True, blank=True)
    rmse = models.FloatField(null=True, blank=True)
    mape = models.FloatField(null=True, blank=True)
    backtest_json = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        db_table = "forecasting_runs"
        ordering = ["-created_at"]


class ForecastResult(TimeStampedModel):
    run = models.ForeignKey(ForecastingRun, on_delete=models.CASCADE, related_name="results")
    forecast_date = models.DateField(db_index=True)
    predicted_value = models.FloatField()
    lower_bound = models.FloatField(null=True, blank=True)
    upper_bound = models.FloatField(null=True, blank=True)
    actual_value = models.FloatField(null=True, blank=True)

    class Meta:
        db_table = "forecast_results"
        ordering = ["forecast_date"]
        indexes = [
            models.Index(fields=["run", "forecast_date"]),
        ]
