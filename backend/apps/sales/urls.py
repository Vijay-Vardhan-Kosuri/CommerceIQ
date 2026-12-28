from django.urls import path

from .views import SalesExportView, SalesOverviewView

urlpatterns = [
    path("overview/", SalesOverviewView.as_view(), name="sales-overview"),
    path("export/", SalesExportView.as_view(), name="sales-export"),
]
