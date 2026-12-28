from datetime import datetime
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import Sum
from django.db.models.functions import Coalesce, TruncDate
from ml.forecasting.pipeline import SUPPORTED_ALGORITHMS, run_forecast_pipeline
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.orders.models import Order, OrderItem
from apps.rbac.permissions import HasPermission

from .models import ForecastingModel, ForecastingRun, ForecastResult
from .serializers import ForecastingModelSerializer, ForecastingRunSerializer


def _extract_series(business, target_type: str, target_id: int | None) -> list[dict]:
    if target_type == "product_demand":
        qs = OrderItem.objects.filter(order__business=business).exclude(order__status="cancelled")
        if target_id:
            qs = qs.filter(product_id=target_id)
        rows = (
            qs.annotate(day=TruncDate("order__order_date"))
            .values("day")
            .annotate(val=Coalesce(Sum("quantity"), 0))
            .order_by("day")
        )
        return [{"date": r["day"].isoformat(), "value": float(r["val"])} for r in rows if r["day"]]

    if target_type == "category_demand":
        qs = OrderItem.objects.filter(order__business=business).exclude(order__status="cancelled")
        if target_id:
            qs = qs.filter(product__category_id=target_id)
        rows = (
            qs.annotate(day=TruncDate("order__order_date"))
            .values("day")
            .annotate(val=Coalesce(Sum("quantity"), 0))
            .order_by("day")
        )
        return [{"date": r["day"].isoformat(), "value": float(r["val"])} for r in rows if r["day"]]

    # Default: daily_sales / weekly_sales / monthly_revenue -> daily revenue series
    rows = (
        Order.objects.filter(business=business)
        .exclude(status="cancelled")
        .annotate(day=TruncDate("order_date"))
        .values("day")
        .annotate(val=Coalesce(Sum("net_amount"), Decimal("0.00")))
        .order_by("day")
    )
    return [{"date": r["day"].isoformat(), "value": float(r["val"])} for r in rows if r["day"]]


class TrainAndForecastView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("forecasting:run")]

    @transaction.atomic
    def post(self, request):
        business = request.user.business
        algorithm = request.data.get("algorithm", "random_forest")
        target_type = request.data.get("target_type", "daily_sales")
        target_id = request.data.get("target_id")
        horizon_days = int(request.data.get("horizon_days", 30))

        if algorithm not in SUPPORTED_ALGORITHMS:
            return Response(
                {"detail": f"Unsupported algorithm. Supported: {sorted(SUPPORTED_ALGORITHMS)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if horizon_days not in (7, 30, 90):
            horizon_days = max(1, min(horizon_days, 90))

        records = _extract_series(business, target_type, int(target_id) if target_id else None)
        try:
            output = run_forecast_pipeline(
                records=records,
                algorithm=algorithm,
                horizon_days=horizon_days,
                artifact_dir=settings.ML_MODEL_STORAGE_DIR,
                model_tag=f"biz_{business.id}_{target_type}",
            )
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        latest_version = (
            ForecastingModel.objects.filter(business=business, algorithm=algorithm, target_type=target_type)
            .order_by("-version")
            .values_list("version", flat=True)
            .first()
            or 0
        )

        model_obj = ForecastingModel.objects.create(
            business=business,
            name=f"{target_type.replace('_', ' ').title()} ({algorithm.replace('_', ' ').title()})",
            algorithm=algorithm,
            target_type=target_type,
            version=latest_version + 1,
            artifact_path=output.artifact_path or "",
            metrics_json=output.metrics,
        )

        run_obj = ForecastingRun.objects.create(
            business=business,
            model=model_obj,
            triggered_by=request.user,
            target_type=target_type,
            target_id=int(target_id) if target_id else None,
            horizon_days=horizon_days,
            status="completed",
            train_start=datetime.strptime(output.train_start, "%Y-%m-%d").date(),
            train_end=datetime.strptime(output.train_end, "%Y-%m-%d").date(),
            test_start=datetime.strptime(output.test_start, "%Y-%m-%d").date(),
            test_end=datetime.strptime(output.test_end, "%Y-%m-%d").date(),
            mae=output.metrics["mae"],
            rmse=output.metrics["rmse"],
            mape=output.metrics["mape"],
            backtest_json=output.backtest,
            notes="Forecasts are statistical estimates with 95% prediction intervals, not guaranteed outcomes.",
        )

        ForecastResult.objects.bulk_create(
            [
                ForecastResult(
                    run=run_obj,
                    forecast_date=datetime.strptime(item["forecast_date"], "%Y-%m-%d").date(),
                    predicted_value=item["predicted_value"],
                    lower_bound=item["lower_bound"],
                    upper_bound=item["upper_bound"],
                )
                for item in output.predictions
            ]
        )

        log_audit_event(
            business=business,
            actor=request.user,
            action="forecasting.model_trained",
            resource_type="ForecastingRun",
            resource_id=str(run_obj.id),
            metadata={"algorithm": algorithm, "horizon_days": horizon_days, "metrics": output.metrics},
            request=request,
        )
        return Response(ForecastingRunSerializer(run_obj).data, status=status.HTTP_201_CREATED)


class ForecastingRunViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ForecastingRunSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("forecasting:view")]

    def get_queryset(self):
        return (
            ForecastingRun.objects.filter(business=self.request.user.business)
            .select_related("model")
            .prefetch_related("results")
        )


class ForecastingModelViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ForecastingModelSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("forecasting:view")]
    pagination_class = None

    def get_queryset(self):
        return ForecastingModel.objects.filter(business=self.request.user.business)


class ModelComparisonView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("forecasting:view")]

    def get(self, request):
        runs = (
            ForecastingRun.objects.filter(business=request.user.business, status="completed")
            .select_related("model")
            .order_by("rmse")[:20]
        )
        return Response(
            {
                "models": [
                    {
                        "run_id": r.id,
                        "model_name": r.model.name,
                        "algorithm": r.model.algorithm,
                        "version": r.model.version,
                        "target_type": r.target_type,
                        "horizon_days": r.horizon_days,
                        "mae": r.mae,
                        "rmse": r.rmse,
                        "mape": r.mape,
                        "created_at": r.created_at.isoformat(),
                    }
                    for r in runs
                ]
            }
        )
