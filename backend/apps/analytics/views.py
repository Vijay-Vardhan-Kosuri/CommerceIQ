import csv
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import Coalesce, TruncDate
from django.http import HttpResponse
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.customers.models import Customer
from apps.orders.models import Order, OrderItem
from apps.products.models import Product
from apps.rbac.permissions import HasPermission
from apps.sales.views import get_trunc_func, parse_date_range


class ExecutiveDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("dashboard:view")]

    def get(self, request):
        business = request.user.business
        start_date, end_date = parse_date_range(request)
        granularity = request.query_params.get("granularity", "daily")
        trunc = get_trunc_func(granularity)

        orders = Order.objects.filter(
            business=business,
            order_date__date__gte=start_date,
            order_date__date__lte=end_date,
        ).exclude(status="cancelled")

        agg = orders.aggregate(
            total_revenue=Coalesce(Sum("net_amount"), Decimal("0.00")),
            total_orders=Count("id"),
        )
        item_agg = OrderItem.objects.filter(order__in=orders).aggregate(
            total_units=Coalesce(Sum("quantity"), 0),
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

        total_revenue = float(agg["total_revenue"])
        total_orders = agg["total_orders"]
        total_cost = float(item_agg["total_cost"])
        gross_profit = total_revenue - total_cost
        profit_margin = round((gross_profit / total_revenue * 100), 2) if total_revenue > 0 else 0.0
        aov = round((total_revenue / total_orders), 2) if total_orders > 0 else 0.0

        total_customers = Customer.objects.filter(business=business).count()
        total_products = Product.objects.filter(business=business, is_active=True).count()

        # Customer retention rate (customers with >1 order)
        repeat_customers = (
            Order.objects.filter(business=business)
            .exclude(status="cancelled")
            .values("customer_id")
            .annotate(cnt=Count("id"))
            .filter(cnt__gt=1)
            .count()
        )
        active_buyers = (
            Order.objects.filter(business=business)
            .exclude(status="cancelled")
            .values("customer_id")
            .distinct()
            .count()
        )
        retention_rate = round((repeat_customers / active_buyers * 100), 2) if active_buyers > 0 else 0.0

        # Growth vs previous period
        period_days = max((end_date - start_date).days, 1)
        prev_end = start_date - timedelta(days=1)
        prev_start = prev_end - timedelta(days=period_days)
        prev_orders = Order.objects.filter(
            business=business,
            order_date__date__gte=prev_start,
            order_date__date__lte=prev_end,
        ).exclude(status="cancelled")
        prev_rev = float(
            prev_orders.aggregate(total=Coalesce(Sum("net_amount"), Decimal("0.00"))).get("total", 0)
        )
        prev_cnt = prev_orders.count()
        revenue_growth = round(((total_revenue - prev_rev) / prev_rev * 100), 2) if prev_rev > 0 else 0.0
        sales_growth = round(((total_orders - prev_cnt) / prev_cnt * 100), 2) if prev_cnt > 0 else 0.0

        revenue_trend = [
            {
                "period": row["period"].strftime("%Y-%m-%d") if row["period"] else "",
                "revenue": float(row["revenue"]),
                "orders": row["orders"],
            }
            for row in orders.annotate(period=trunc("order_date"))
            .values("period")
            .annotate(revenue=Coalesce(Sum("net_amount"), Decimal("0.00")), orders=Count("id"))
            .order_by("period")
        ]

        acquisition_trend = [
            {
                "period": row["period"].strftime("%Y-%m-%d") if row["period"] else "",
                "new_customers": row["count"],
            }
            for row in Customer.objects.filter(
                business=business,
                acquired_at__date__gte=start_date,
                acquired_at__date__lte=end_date,
            )
            .annotate(period=trunc("acquired_at"))
            .values("period")
            .annotate(count=Count("id"))
            .order_by("period")
        ]

        top_products = [
            {
                "product_id": r["product_id"],
                "name": r["product__name"],
                "sku": r["product__sku"],
                "units_sold": r["units"],
                "revenue": float(r["revenue"]),
            }
            for r in OrderItem.objects.filter(order__in=orders)
            .values("product_id", "product__name", "product__sku")
            .annotate(
                units=Coalesce(Sum("quantity"), 0), revenue=Coalesce(Sum("line_total"), Decimal("0.00"))
            )
            .order_by("-revenue")[:8]
        ]

        top_categories = [
            {
                "category": r["product__category__name"] or "Uncategorized",
                "revenue": float(r["revenue"]),
                "units_sold": r["units"],
            }
            for r in OrderItem.objects.filter(order__in=orders)
            .values("product__category__name")
            .annotate(
                units=Coalesce(Sum("quantity"), 0), revenue=Coalesce(Sum("line_total"), Decimal("0.00"))
            )
            .order_by("-revenue")[:8]
        ]

        regional_sales = [
            {
                "region": r["region"],
                "revenue": float(r["revenue"]),
                "orders": r["orders"],
            }
            for r in orders.values("region")
            .annotate(revenue=Coalesce(Sum("net_amount"), Decimal("0.00")), orders=Count("id"))
            .order_by("-revenue")
        ]

        return Response(
            {
                "filters": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "granularity": granularity,
                },
                "kpis": {
                    "total_revenue": round(total_revenue, 2),
                    "total_orders": total_orders,
                    "total_customers": total_customers,
                    "average_order_value": aov,
                    "total_products": total_products,
                    "total_units_sold": item_agg["total_units"],
                    "gross_profit": round(gross_profit, 2),
                    "profit_margin_pct": profit_margin,
                    "customer_retention_rate_pct": retention_rate,
                    "revenue_growth_pct": revenue_growth,
                    "sales_growth_pct": sales_growth,
                },
                "revenue_trend": revenue_trend,
                "customer_acquisition_trend": acquisition_trend,
                "top_products": top_products,
                "top_categories": top_categories,
                "regional_sales": regional_sales,
            }
        )


class ExecutiveDashboardExportView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("dashboard:export")]

    def get(self, request):
        business = request.user.business
        start_date, end_date = parse_date_range(request)
        orders = (
            Order.objects.filter(
                business=business,
                order_date__date__gte=start_date,
                order_date__date__lte=end_date,
            )
            .exclude(status="cancelled")
            .annotate(day=TruncDate("order_date"))
            .values("day")
            .annotate(orders=Count("id"), revenue=Coalesce(Sum("net_amount"), Decimal("0.00")))
            .order_by("day")
        )
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="executive_dashboard_summary.csv"'
        writer = csv.writer(response)
        writer.writerow(["Date", "Orders", "Net Revenue"])
        for row in orders:
            writer.writerow(
                [row["day"].isoformat() if row["day"] else "", row["orders"], str(row["revenue"])]
            )
        log_audit_event(
            business=business,
            actor=request.user,
            action="dashboard.exported",
            resource_type="Dashboard",
            metadata={"start_date": start_date.isoformat(), "end_date": end_date.isoformat()},
            request=request,
        )
        return response
