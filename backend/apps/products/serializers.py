from rest_framework import serializers

from .models import Brand, Product, ProductCategory, Supplier


class ProductCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCategory
        fields = ["id", "name", "slug", "parent", "created_at"]
        read_only_fields = ["id", "created_at"]


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ["id", "name", "slug", "created_at"]
        read_only_fields = ["id", "created_at"]


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ["id", "name", "contact_email", "lead_time_days", "created_at"]
        read_only_fields = ["id", "created_at"]


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True, default="")
    brand_name = serializers.CharField(source="brand.name", read_only=True, default="")
    supplier_name = serializers.CharField(source="supplier.name", read_only=True, default="")
    unit_margin = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "sku",
            "name",
            "description",
            "category",
            "category_name",
            "brand",
            "brand_name",
            "supplier",
            "supplier_name",
            "unit_cost",
            "unit_price",
            "unit_margin",
            "reorder_point",
            "safety_stock",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "unit_margin", "created_at", "updated_at"]
