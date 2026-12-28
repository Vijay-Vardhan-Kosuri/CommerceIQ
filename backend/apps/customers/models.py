from django.db import models

from apps.businesses.models import BusinessScopedModel, TimeStampedModel


class Customer(BusinessScopedModel):
    external_id = models.CharField(max_length=100, blank=True, default="", db_index=True)
    email = models.EmailField(db_index=True)
    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=40, blank=True, default="")
    country = models.CharField(max_length=100, default="United States", db_index=True)
    region = models.CharField(max_length=100, default="North America", db_index=True)
    city = models.CharField(max_length=120, blank=True, default="")
    acquired_at = models.DateTimeField(db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "customers"
        unique_together = [("business", "email")]
        ordering = ["-acquired_at"]
        indexes = [
            models.Index(fields=["business", "region"]),
            models.Index(fields=["business", "acquired_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.full_name} ({self.email})"


class CustomerAddress(TimeStampedModel):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="addresses")
    address_type = models.CharField(max_length=32, default="shipping")
    street = models.CharField(max_length=255)
    city = models.CharField(max_length=120)
    state = models.CharField(max_length=120, blank=True, default="")
    postal_code = models.CharField(max_length=30)
    country = models.CharField(max_length=100)
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = "customer_addresses"


class MarketingCampaign(BusinessScopedModel):
    name = models.CharField(max_length=200)
    channel = models.CharField(max_length=80, db_index=True)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "marketing_campaigns"
        ordering = ["-start_date"]


class CampaignInteraction(TimeStampedModel):
    campaign = models.ForeignKey(MarketingCampaign, on_delete=models.CASCADE, related_name="interactions")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="campaign_interactions")
    interaction_type = models.CharField(max_length=50, default="click")
    converted = models.BooleanField(default=False)
    attributed_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    occurred_at = models.DateTimeField(db_index=True)

    class Meta:
        db_table = "campaign_interactions"
