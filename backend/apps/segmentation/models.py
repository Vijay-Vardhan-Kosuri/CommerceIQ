from django.db import models

from apps.businesses.models import BusinessScopedModel
from apps.customers.models import Customer


class CustomerSegment(BusinessScopedModel):
    name = models.CharField(max_length=120)
    code = models.SlugField(max_length=120)
    description = models.TextField(blank=True, default="")
    criteria_json = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "customer_segments"
        unique_together = [("business", "code")]
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class CustomerSegmentAssignment(BusinessScopedModel):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="segment_assignments")
    segment = models.ForeignKey(CustomerSegment, on_delete=models.CASCADE, related_name="assignments")
    recency_days = models.PositiveIntegerField()
    frequency_count = models.PositiveIntegerField()
    monetary_value = models.DecimalField(max_digits=14, decimal_places=2)
    r_score = models.PositiveSmallIntegerField()
    f_score = models.PositiveSmallIntegerField()
    m_score = models.PositiveSmallIntegerField()
    rfm_score = models.CharField(max_length=10)
    computed_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "customer_segment_assignments"
        unique_together = [("business", "customer")]
        indexes = [
            models.Index(fields=["business", "segment"]),
        ]
