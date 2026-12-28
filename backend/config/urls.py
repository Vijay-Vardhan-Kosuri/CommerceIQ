from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView


def health_check(_request):
    return JsonResponse({"status": "ok", "service": "ecommerce-analytics-platform"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/users/", include("apps.accounts.user_urls")),
    path("api/v1/roles/", include("apps.rbac.role_urls")),
    path("api/v1/permissions/", include("apps.rbac.permission_urls")),
    path("api/v1/settings/", include("apps.businesses.urls")),
    path("api/v1/dashboard/", include("apps.analytics.dashboard_urls")),
    path("api/v1/sales/", include("apps.sales.urls")),
    path("api/v1/products/", include("apps.products.urls")),
    path("api/v1/customers/", include("apps.customers.urls")),
    path("api/v1/orders/", include("apps.orders.urls")),
    path("api/v1/segments/", include("apps.segmentation.urls")),
    path("api/v1/inventory/", include("apps.inventory.urls")),
    path("api/v1/forecasting/", include("apps.forecasting.urls")),
    path("api/v1/datasets/", include("apps.data_management.dataset_urls")),
    path("api/v1/imports/", include("apps.data_management.import_urls")),
    path("api/v1/sql-workspace/", include("apps.sql_workspace.urls")),
    path("api/v1/reports/", include("apps.reports.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/audit-logs/", include("apps.audit.urls")),
]
