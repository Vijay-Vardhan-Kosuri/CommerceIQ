from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import InventoryAnalyticsView, InventoryViewSet

router = DefaultRouter()
router.register("", InventoryViewSet, basename="inventory")

urlpatterns = [
    path("analytics/", InventoryAnalyticsView.as_view(), name="inventory-analytics"),
    path("", include(router.urls)),
]
