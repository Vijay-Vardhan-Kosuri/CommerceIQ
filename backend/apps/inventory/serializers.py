from rest_framework import serializers

from .models import Inventory, InventoryMovement


class InventoryMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryMovement
        fields = ["id", "movement_type", "quantity_delta", "reference", "notes", "moved_at"]


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_sku = serializers.CharField(source="product.sku", read_only=True)
    reorder_point = serializers.IntegerField(source="product.reorder_point", read_only=True)
    available_quantity = serializers.IntegerField(read_only=True)
    movements = InventoryMovementSerializer(many=True, read_only=True)

    class Meta:
        model = Inventory
        fields = [
            "id",
            "product",
            "product_name",
            "product_sku",
            "quantity_on_hand",
            "quantity_reserved",
            "available_quantity",
            "reorder_point",
            "warehouse_location",
            "last_restocked_at",
            "movements",
            "updated_at",
        ]
