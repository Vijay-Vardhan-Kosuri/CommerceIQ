from django.db import models

from apps.businesses.models import BusinessScopedModel, TimeStampedModel
from apps.products.models import Product


class Inventory(BusinessScopedModel):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name="inventory")
    quantity_on_hand = models.IntegerField(default=0)
    quantity_reserved = models.IntegerField(default=0)
    warehouse_location = models.CharField(max_length=120, default="Main Warehouse")
    last_restocked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "inventory"
        verbose_name_plural = "Inventory"
        indexes = [
            models.Index(fields=["business", "quantity_on_hand"]),
        ]

    @property
    def available_quantity(self) -> int:
        return max(0, self.quantity_on_hand - self.quantity_reserved)


class InventoryMovement(TimeStampedModel):
    class MovementType(models.TextChoices):
        RESTOCK = "restock", "Restock"
        SALE = "sale", "Sale"
        RETURN = "return", "Return"
        ADJUSTMENT = "adjustment", "Adjustment"

    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name="movements")
    movement_type = models.CharField(max_length=24, choices=MovementType.choices, db_index=True)
    quantity_delta = models.IntegerField()
    reference = models.CharField(max_length=150, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    moved_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "inventory_movements"
        ordering = ["-moved_at"]
