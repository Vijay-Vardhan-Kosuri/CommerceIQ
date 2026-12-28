from rest_framework import serializers

from .models import ForecastingModel, ForecastingRun, ForecastResult


class ForecastResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ForecastResult
        fields = ["id", "forecast_date", "predicted_value", "lower_bound", "upper_bound", "actual_value"]


class ForecastingModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ForecastingModel
        fields = [
            "id",
            "name",
            "algorithm",
            "target_type",
            "version",
            "metrics_json",
            "is_active",
            "created_at",
        ]


class ForecastingRunSerializer(serializers.ModelSerializer):
    model_name = serializers.CharField(source="model.name", read_only=True)
    algorithm = serializers.CharField(source="model.algorithm", read_only=True)
    results = ForecastResultSerializer(many=True, read_only=True)

    class Meta:
        model = ForecastingRun
        fields = [
            "id",
            "model",
            "model_name",
            "algorithm",
            "target_type",
            "target_id",
            "horizon_days",
            "status",
            "train_start",
            "train_end",
            "test_start",
            "test_end",
            "mae",
            "rmse",
            "mape",
            "backtest_json",
            "notes",
            "results",
            "created_at",
        ]
