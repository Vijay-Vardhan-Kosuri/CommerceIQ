from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ForecastingModelViewSet,
    ForecastingRunViewSet,
    ModelComparisonView,
    TrainAndForecastView,
)

router = DefaultRouter()
router.register("runs", ForecastingRunViewSet, basename="forecasting-runs")
router.register("models", ForecastingModelViewSet, basename="forecasting-models")

urlpatterns = [
    path("train/", TrainAndForecastView.as_view(), name="forecasting-train"),
    path("compare/", ModelComparisonView.as_view(), name="forecasting-compare"),
    path("", include(router.urls)),
]
