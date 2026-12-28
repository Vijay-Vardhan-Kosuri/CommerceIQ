from datetime import datetime
from decimal import Decimal

from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.orders.models import OrderItem, Return
from apps.rbac.permissions import HasPermission

from .models import Brand, Product, ProductCategory, Supplier
from .serializers import (
    BrandSerializer,
    ProductCategorySerializer,
    ProductSerializer,
    SupplierSerializer,
)


def _parse_date(val: str | None):
    if not val:
        return None
    try:
        return datetime.strptime(val, "%Y-%m-%d").date()
    except ValueError:
        return None


class ProductCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = ProductCategorySerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("products:view")]
    pagination_class = None

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("products:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        return ProductCategory.objects.filter(business=self.request.user.business)

    def perform_create(self, serializer):
        serializer.save(business=self.request.user.business)


class BrandViewSet(viewsets.ModelViewSet):
    serializer_class = BrandSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("products:view")]
    pagination_class = None

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("products:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        return Brand.objects.filter(business=self.request.user.business)

    def perform_create(self, serializer):
        serializer.save(business=self.request.user.business)


class SupplierViewSet(viewsets.ModelViewSet):
    serializer_class = SupplierSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("products:view")]
    pagination_class = None

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("products:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        return Supplier.objects.filter(business=self.request.user.business)

    def perform_create(self, serializer):
        serializer.save(business=self.request.user.business)


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("products:view")]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category", "brand", "is_active"]
    search_fields = ["sku", "name", "description"]
    ordering_fields = ["name", "unit_price", "unit_cost", "created_at"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("products:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        qs = Product.objects.select_related("category", "brand", "supplier").filter(
            business=self.request.user.business
        )
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")
        if min_price:
            qs = qs.filter(unit_price__gte=min_price)
        if max_price:
            qs = qs.filter(unit_price__lte=max_price)
        return qs

    def perform_create(self, serializer):
        product = serializer.save(business=self.request.user.business)
        log_audit_event(
            business=self.request.user.business,
            actor=self.request.user,
            action="products.created",
            resource_type="Product",
            resource_id=str(product.id),
            metadata={"sku": product.sku, "name": product.name},
            request=self.request,
        )

    def perform_update(self, serializer):
        product = serializer.save()
        log_audit_event(
            business=self.request.user.business,
            actor=self.request.user,
            action="products.updated",
            resource_type="Product",
            resource_id=str(product.id),
            metadata={"sku": product.sku},
            request=self.request,
        )

    @action(detail=False, methods=["get"])
    def compare(self, request):
        ids_param = request.query_params.get("ids", "")
        product_ids = [int(i) for i in ids_param.split(",") if i.strip().isdigit()]
        if not product_ids:
            return Response({"results": []})

        products = Product.objects.filter(business=request.user.business, id__in=product_ids).select_related(
            "category", "brand"
        )
        results = []
        for p in products:
            agg = (
                OrderItem.objects.filter(product=p, order__business=request.user.business)
                .exclude(order__status="cancelled")
                .aggregate(
                    units_sold=Coalesce(Sum("quantity"), 0),
                    revenue=Coalesce(Sum("line_total"), Decimal("0.00")),
                    cost=Coalesce(
                        Sum(
                            ExpressionWrapper(
                                F("quantity") * F("unit_cost"),
                                output_field=DecimalField(max_digits=14, decimal_places=2),
                            )
                        ),
                        Decimal("0.00"),
                    ),
                )
            )
            returned_units = (
                Return.objects.filter(
                    order_item__product=p, order_item__order__business=request.user.business
                )
                .aggregate(total=Coalesce(Sum("quantity"), 0))
                .get("total", 0)
            )
            revenue = float(agg["revenue"])
            cost = float(agg["cost"])
            profit = revenue - cost
            results.append(
                {
                    "id": p.id,
                    "sku": p.sku,
                    "name": p.name,
                    "category": p.category.name if p.category else "",
                    "brand": p.brand.name if p.brand else "",
                    "unit_price": float(p.unit_price),
                    "unit_cost": float(p.unit_cost),
                    "units_sold": agg["units_sold"],
                    "returned_units": returned_units,
                    "revenue": round(revenue, 2),
                    "gross_profit": round(profit, 2),
                    "profit_margin_pct": round((profit / revenue * 100) if revenue > 0 else 0.0, 2),
                }
            )
        return Response({"results": results})


class ProductPerformanceAnalyticsView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("products:view")]

    def get(self, request):
        business = request.user.business
        start_date = _parse_date(request.query_params.get("start_date"))
        end_date = _parse_date(request.query_params.get("end_date"))
        category_id = request.query_params.get("category")
        brand_id = request.query_params.get("brand")
        region = request.query_params.get("region")
        min_price = request.query_params.get("min_price")
        max_price = request.query_params.get("max_price")

        items = OrderItem.objects.filter(order__business=business).exclude(order__status="cancelled")
        if start_date:
            items = items.filter(order__order_date__date__gte=start_date)
        if end_date:
            items = items.filter(order__order_date__date__lte=end_date)
        if category_id:
            items = items.filter(product__category_id=category_id)
        if brand_id:
            items = items.filter(product__brand_id=brand_id)
        if region:
            items = items.filter(order__region__iexact=region)
        if min_price:
            items = items.filter(product__unit_price__gte=min_price)
        if max_price:
            items = items.filter(product__unit_price__lte=max_price)

        product_stats = (
            items.values(
                "product_id",
                "product__sku",
                "product__name",
                "product__category__name",
                "product__brand__name",
                "product__unit_price",
                "product__unit_cost",
            )
            .annotate(
                units_sold=Coalesce(Sum("quantity"), 0),
                revenue=Coalesce(Sum("line_total"), Decimal("0.00")),
                total_cost=Coalesce(
                    Sum(
                        ExpressionWrapper(
                            F("quantity") * F("unit_cost"),
                            output_field=DecimalField(max_digits=14, decimal_places=2),
                        )
                    ),
                    Decimal("0.00"),
                ),
            )
            .order_by("-revenue")
        )

        total_revenue = sum(float(r["revenue"]) for r in product_stats)
        returns_by_product = {
            r["order_item__product_id"]: r["returned_qty"]
            for r in Return.objects.filter(order_item__order__business=business)
            .values("order_item__product_id")
            .annotate(returned_qty=Coalesce(Sum("quantity"), 0))
        }

        ranked = []
        for idx, row in enumerate(product_stats, start=1):
            rev = float(row["revenue"])
            cost = float(row["total_cost"])
            profit = rev - cost
            units = row["units_sold"]
            ret_units = returns_by_product.get(row["product_id"], 0)
            ranked.append(
                {
                    "rank": idx,
                    "product_id": row["product_id"],
                    "sku": row["product__sku"],
                    "name": row["product__name"],
                    "category": row["product__category__name"] or "Uncategorized",
                    "brand": row["product__brand__name"] or "Unbranded",
                    "unit_price": float(row["product__unit_price"]),
                    "units_sold": units,
                    "revenue": round(rev, 2),
                    "gross_profit": round(profit, 2),
                    "profit_margin_pct": round((profit / rev * 100) if rev > 0 else 0.0, 2),
                    "revenue_contribution_pct": round(
                        (rev / total_revenue * 100) if total_revenue > 0 else 0.0, 2
                    ),
                    "returned_units": ret_units,
                    "return_rate_pct": round((ret_units / units * 100) if units > 0 else 0.0, 2),
                }
            )

        category_breakdown = (
            items.values("product__category__name")
            .annotate(
                revenue=Coalesce(Sum("line_total"), Decimal("0.00")),
                units_sold=Coalesce(Sum("quantity"), 0),
            )
            .order_by("-revenue")
        )

        brand_breakdown = (
            items.values("product__brand__name")
            .annotate(
                revenue=Coalesce(Sum("line_total"), Decimal("0.00")),
                units_sold=Coalesce(Sum("quantity"), 0),
            )
            .order_by("-revenue")
        )

        return Response(
            {
                "summary": {
                    "total_products_sold": len(ranked),
                    "total_revenue": round(total_revenue, 2),
                    "total_units_sold": sum(r["units_sold"] for r in ranked),
                },
                "products": ranked,
                "best_selling": ranked[:5],
                "worst_performing": list(reversed(ranked[-5:])) if ranked else [],
                "category_performance": [
                    {
                        "category": c["product__category__name"] or "Uncategorized",
                        "revenue": float(c["revenue"]),
                        "units_sold": c["units_sold"],
                    }
                    for c in category_breakdown
                ],
                "brand_performance": [
                    {
                        "brand": b["product__brand__name"] or "Unbranded",
                        "revenue": float(b["revenue"]),
                        "units_sold": b["units_sold"],
                    }
                    for b in brand_breakdown
                ],
            }
        )
