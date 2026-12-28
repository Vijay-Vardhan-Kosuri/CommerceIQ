from django.db import models
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Business(TimeStampedModel):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    industry = models.CharField(max_length=120, default="Retail & E-Commerce")
    currency = models.CharField(max_length=10, default="USD")
    timezone = models.CharField(max_length=64, default="UTC")
    low_stock_threshold = models.PositiveIntegerField(default=15)
    high_value_order_threshold = models.DecimalField(max_digits=12, decimal_places=2, default=500.00)
    is_active = models.BooleanField(default=True, db_index=True)
    settings_json = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "businesses"
        ordering = ["name"]
        verbose_name_plural = "Businesses"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name) or "business"
            slug = base_slug
            counter = 1
            while Business.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class BusinessScopedModel(TimeStampedModel):
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name="%(app_label)s_%(class)s_set",
        db_index=True,
    )

    class Meta:
        abstract = True
