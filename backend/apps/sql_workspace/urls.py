from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AllowedSchemaView,
    ExecuteSQLView,
    ExportSQLResultView,
    QueryHistoryView,
    SavedQueryViewSet,
)

router = DefaultRouter()
router.register("saved", SavedQueryViewSet, basename="saved-queries")

urlpatterns = [
    path("execute/", ExecuteSQLView.as_view(), name="sql-execute"),
    path("export/", ExportSQLResultView.as_view(), name="sql-export"),
    path("history/", QueryHistoryView.as_view(), name="sql-history"),
    path("schema/", AllowedSchemaView.as_view(), name="sql-schema"),
    path("", include(router.urls)),
]
