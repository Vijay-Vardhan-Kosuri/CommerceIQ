from django.db import models

from apps.businesses.models import BusinessScopedModel, TimeStampedModel
from apps.customers.models import Customer
from apps.products.models import Product


class Order(BusinessScopedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"
        REFUNDED = "refunded", "Refunded"

    order_number = models.CharField(max_length=80, db_index=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.DELIVERED, db_index=True)
    order_date = models.DateTimeField(db_index=True)
    region = models.CharField(max_length=100, default="North America", db_index=True)
    channel = models.CharField(max_length=60, default="web")
    gross_amount = models.DecimalField(max_digits=14, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    net_amount = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = "orders"
        unique_together = [("business", "order_number")]
        ordering = ["-order_date"]
        indexes = [
            models.Index(fields=["business", "order_date"]),
            models.Index(fields=["business", "status", "order_date"]),
            models.Index(fields=["business", "region"]),
        ]

    def __str__(self) -> str:
        return self.order_number


class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="order_items")
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = "order_items"
        indexes = [
            models.Index(fields=["order", "product"]),
        ]


class Payment(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
    method = models.CharField(max_length=50, default="card")
    status = models.CharField(max_length=30, default="captured")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    paid_at = models.DateTimeField(db_index=True)

    class Meta:
        db_table = "payments"


class Refund(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="refunds")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    reason = models.CharField(max_length=255, blank=True, default="")
    refunded_at = models.DateTimeField(db_index=True)

    class Meta:
        db_table = "refunds"


class Return(TimeStampedModel):
    order_item = models.ForeignKey(OrderItem, on_delete=models.CASCADE, related_name="returns")
    quantity = models.PositiveIntegerField()
    reason = models.CharField(max_length=255, blank=True, default="")
    returned_at = models.DateTimeField(db_index=True)

    class Meta:
        db_table = "returns"
