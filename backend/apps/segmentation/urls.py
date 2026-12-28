from django.urls import path

from .views import RunRFMSegmentationView, SegmentationExportView, SegmentationSummaryView

urlpatterns = [
    path("summary/", SegmentationSummaryView.as_view(), name="segmentation-summary"),
    path("run/", RunRFMSegmentationView.as_view(), name="segmentation-run"),
    path("export/", SegmentationExportView.as_view(), name="segmentation-export"),
]
