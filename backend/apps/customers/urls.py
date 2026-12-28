from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CustomerAnalyticsView,
    CustomerExportView,
    CustomerViewSet,
    MarketingCampaignViewSet,
)

router = DefaultRouter()
router.register("campaigns", MarketingCampaignViewSet, basename="marketing-campaigns")
router.register("", CustomerViewSet, basename="customers")

urlpatterns = [
    path("analytics/", CustomerAnalyticsView.as_view(), name="customer-analytics"),
    path("export/", CustomerExportView.as_view(), name="customer-export"),
    path("", include(router.urls)),
]
