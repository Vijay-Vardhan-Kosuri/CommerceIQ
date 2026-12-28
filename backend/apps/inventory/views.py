from datetime import timedelta

from django.db import transaction
from django.db.models import Sum
from django.db.models.functions import Coalesce
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.orders.models import OrderItem
from apps.rbac.permissions import HasPermission

from .models import Inventory, InventoryMovement
from .serializers import InventorySerializer


class InventoryViewSet(viewsets.ModelViewSet):
    serializer_class = InventorySerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("inventory:view")]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "adjust"):
            return [permissions.IsAuthenticated(), HasPermission("inventory:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        return (
            Inventory.objects.filter(business=self.request.user.business)
            .select_related("product", "product__supplier")
            .prefetch_related("movements")
        )

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def adjust(self, request, pk=None):
        inv = self.get_object()
        delta = int(request.data.get("quantity_delta", 0))
        movement_type = request.data.get("movement_type", "adjustment")
        reference = request.data.get("reference", "Manual Adjustment")
        notes = request.data.get("notes", "")

        new_qty = inv.quantity_on_hand + delta
        if new_qty < 0:
            return Response(
                {"detail": "Adjustment would result in negative stock on hand."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        inv.quantity_on_hand = new_qty
        if delta > 0 and movement_type == "restock":
            inv.last_restocked_at = timezone.now()
        inv.save()

        InventoryMovement.objects.create(
            inventory=inv,
            movement_type=movement_type,
            quantity_delta=delta,
            reference=reference,
            notes=notes,
        )
        log_audit_event(
            business=request.user.business,
            actor=request.user,
            action="inventory.adjusted",
            resource_type="Inventory",
            resource_id=str(inv.id),
            metadata={"sku": inv.product.sku, "delta": delta, "new_qty": new_qty},
            request=request,
        )
        return Response(InventorySerializer(inv).data)


class InventoryAnalyticsView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("inventory:view")]

    def get(self, request):
        business = request.user.business
        since_30d = timezone.now() - timedelta(days=30)

        sales_30d = {
            r["product_id"]: r["units"]
            for r in OrderItem.objects.filter(
                order__business=business,
                order__order_date__gte=since_30d,
            )
            .exclude(order__status="cancelled")
            .values("product_id")
            .annotate(units=Coalesce(Sum("quantity"), 0))
        }

        inventories = Inventory.objects.filter(business=business).select_related(
            "product", "product__supplier"
        )
        items = []
        low_stock_alerts = []
        out_of_stock = []

        for inv in inventories:
            p = inv.product
            units_30d = sales_30d.get(p.id, 0)
            daily_velocity = units_30d / 30.0
            avail = inv.available_quantity
            days_remaining = round(avail / daily_velocity, 1) if daily_velocity > 0 else 999.0
            lead_time = p.supplier.lead_time_days if p.supplier else 7
            predicted_30d_demand = round(daily_velocity * 30, 0)
            recommended_reorder_qty = max(0, int(predicted_30d_demand + p.safety_stock - avail))
            turnover_rate = round(units_30d / max(inv.quantity_on_hand, 1), 2)

            status_label = "healthy"
            if avail == 0:
                status_label = "out_of_stock"
                out_of_stock.append({"product_id": p.id, "sku": p.sku, "name": p.name})
            elif avail <= p.reorder_point:
                status_label = "low_stock"
                low_stock_alerts.append(
                    {
                        "product_id": p.id,
                        "sku": p.sku,
                        "name": p.name,
                        "available_quantity": avail,
                        "reorder_point": p.reorder_point,
                        "recommended_reorder_qty": recommended_reorder_qty,
                    }
                )

            items.append(
                {
                    "inventory_id": inv.id,
                    "product_id": p.id,
                    "sku": p.sku,
                    "name": p.name,
                    "quantity_on_hand": inv.quantity_on_hand,
                    "quantity_reserved": inv.quantity_reserved,
                    "available_quantity": avail,
                    "reorder_point": p.reorder_point,
                    "units_sold_30d": units_30d,
                    "daily_demand_rate": round(daily_velocity, 2),
                    "predicted_30d_demand": int(predicted_30d_demand),
                    "days_of_inventory_remaining": days_remaining,
                    "inventory_turnover": turnover_rate,
                    "lead_time_days": lead_time,
                    "recommended_reorder_qty": recommended_reorder_qty,
                    "stock_status": status_label,
                    "warehouse_location": inv.warehouse_location,
                }
            )

        return Response(
            {
                "summary": {
                    "total_skus": len(items),
                    "low_stock_count": len(low_stock_alerts),
                    "out_of_stock_count": len(out_of_stock),
                    "total_units_on_hand": sum(i["quantity_on_hand"] for i in items),
                },
                "low_stock_alerts": low_stock_alerts,
                "out_of_stock": out_of_stock,
                "items": items,
            }
        )
