from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DataImportJobViewSet, DataPreviewAndImportView

router = DefaultRouter()
router.register("", DataImportJobViewSet, basename="import-jobs")

urlpatterns = [
    path("upload/", DataPreviewAndImportView.as_view(), name="data-import-upload"),
    path("", include(router.urls)),
]
