from django.urls import path

from .views import ExecutiveDashboardExportView, ExecutiveDashboardView

urlpatterns = [
    path("summary/", ExecutiveDashboardView.as_view(), name="dashboard-summary"),
    path("export/", ExecutiveDashboardExportView.as_view(), name="dashboard-export"),
]
