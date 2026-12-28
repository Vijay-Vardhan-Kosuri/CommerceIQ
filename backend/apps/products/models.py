from django.db import models

from apps.businesses.models import BusinessScopedModel


class ProductCategory(BusinessScopedModel):
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
    )

    class Meta:
        db_table = "product_categories"
        unique_together = [("business", "slug")]
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Brand(BusinessScopedModel):
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160)

    class Meta:
        db_table = "brands"
        unique_together = [("business", "slug")]
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Supplier(BusinessScopedModel):
    name = models.CharField(max_length=200)
    contact_email = models.EmailField(blank=True, default="")
    lead_time_days = models.PositiveIntegerField(default=7)

    class Meta:
        db_table = "suppliers"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Product(BusinessScopedModel):
    sku = models.CharField(max_length=80, db_index=True)
    name = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True, default="")
    category = models.ForeignKey(
        ProductCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    reorder_point = models.PositiveIntegerField(default=20)
    safety_stock = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "products"
        unique_together = [("business", "sku")]
        ordering = ["name"]
        indexes = [
            models.Index(fields=["business", "category"]),
            models.Index(fields=["business", "brand"]),
            models.Index(fields=["business", "is_active"]),
        ]

    @property
    def unit_margin(self):
        return self.unit_price - self.unit_cost

    def __str__(self) -> str:
        return f"{self.sku} - {self.name}"
