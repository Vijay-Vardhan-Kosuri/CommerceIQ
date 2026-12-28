from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BrandViewSet,
    ProductCategoryViewSet,
    ProductPerformanceAnalyticsView,
    ProductViewSet,
    SupplierViewSet,
)

router = DefaultRouter()
router.register("categories", ProductCategoryViewSet, basename="product-categories")
router.register("brands", BrandViewSet, basename="brands")
router.register("suppliers", SupplierViewSet, basename="suppliers")
router.register("", ProductViewSet, basename="products")

urlpatterns = [
    path("analytics/", ProductPerformanceAnalyticsView.as_view(), name="product-analytics"),
    path("", include(router.urls)),
]
