from celery import shared_task
from django.db.models import F

from apps.inventory.models import Inventory

from .models import Notification


@shared_task
def check_low_stock_alerts() -> int:
    created = 0
    low_items = Inventory.objects.select_related("product", "business").filter(
        quantity_on_hand__lte=F("product__reorder_point")
    )
    for inv in low_items:
        exists = Notification.objects.filter(
            business=inv.business,
            alert_type="low_stock",
            title__contains=inv.product.sku,
            is_read=False,
        ).exists()
        if not exists:
            Notification.objects.create(
                business=inv.business,
                alert_type="low_stock",
                severity="warning" if inv.quantity_on_hand > 0 else "critical",
                title=f"Low stock alert: {inv.product.sku}",
                message=f"{inv.product.name} has {inv.quantity_on_hand} units on hand (reorder point: {inv.product.reorder_point}).",
            )
            created += 1
    return created
