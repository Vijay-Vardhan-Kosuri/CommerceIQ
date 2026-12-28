import csv
from datetime import date, datetime, timedelta
from decimal import Decimal

from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import Coalesce, TruncDate, TruncMonth, TruncWeek, TruncYear
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.orders.models import Order, OrderItem, Refund, Return
from apps.rbac.permissions import HasPermission


def parse_date_range(request) -> tuple[date, date]:
    today = timezone.now().date()
    end_str = request.query_params.get("end_date")
    start_str = request.query_params.get("start_date")
    try:
        end_date = datetime.strptime(end_str, "%Y-%m-%d").date() if end_str else today
    except ValueError:
        end_date = today
    try:
        start_date = (
            datetime.strptime(start_str, "%Y-%m-%d").date() if start_str else end_date - timedelta(days=90)
        )
    except ValueError:
        start_date = end_date - timedelta(days=90)
    return start_date, end_date


def get_trunc_func(granularity: str):
    return {
        "daily": TruncDate,
        "weekly": TruncWeek,
        "monthly": TruncMonth,
        "yearly": TruncYear,
    }.get(granularity, TruncDate)


class SalesOverviewView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("sales:view")]

    def get(self, request):
        business = request.user.business
        start_date, end_date = parse_date_range(request)
        granularity = request.query_params.get("granularity", "daily")
        region = request.query_params.get("region")
        channel = request.query_params.get("channel")

        orders = Order.objects.filter(
            business=business,
            order_date__date__gte=start_date,
            order_date__date__lte=end_date,
        ).exclude(status="cancelled")

        if region:
            orders = orders.filter(region__iexact=region)
        if channel:
            orders = orders.filter(channel__iexact=channel)

        totals = orders.aggregate(
            order_count=Count("id"),
            gross_sales=Coalesce(Sum("gross_amount"), Decimal("0.00")),
            discounts=Coalesce(Sum("discount_amount"), Decimal("0.00")),
            tax=Coalesce(Sum("tax_amount"), Decimal("0.00")),
            net_sales=Coalesce(Sum("net_amount"), Decimal("0.00")),
        )

        cogs = (
            OrderItem.objects.filter(order__in=orders)
            .aggregate(
                total=Coalesce(
                    Sum(
                        ExpressionWrapper(
                            F("quantity") * F("unit_cost"),
                            output_field=DecimalField(max_digits=14, decimal_places=2),
                        )
                    ),
                    Decimal("0.00"),
                )
            )
            .get("total", Decimal("0.00"))
        )

        refunds_total = (
            Refund.objects.filter(
                order__business=business,
                refunded_at__date__gte=start_date,
                refunded_at__date__lte=end_date,
            )
            .aggregate(total=Coalesce(Sum("amount"), Decimal("0.00")))
            .get("total", Decimal("0.00"))
        )

        returns_units = (
            Return.objects.filter(
                order_item__order__business=business,
                returned_at__date__gte=start_date,
                returned_at__date__lte=end_date,
            )
            .aggregate(total=Coalesce(Sum("quantity"), 0))
            .get("total", 0)
        )

        net_sales = float(totals["net_sales"])
        gross_profit = net_sales - float(cogs) - float(refunds_total)
        order_count = totals["order_count"]
        aov = round(net_sales / order_count, 2) if order_count > 0 else 0.0
        profit_margin = round((gross_profit / net_sales * 100), 2) if net_sales > 0 else 0.0

        # Period-over-period comparison
        period_days = max((end_date - start_date).days, 1)
        prev_end = start_date - timedelta(days=1)
        prev_start = prev_end - timedelta(days=period_days)
        prev_orders = Order.objects.filter(
            business=business,
            order_date__date__gte=prev_start,
            order_date__date__lte=prev_end,
        ).exclude(status="cancelled")
        prev_net = float(
            prev_orders.aggregate(total=Coalesce(Sum("net_amount"), Decimal("0.00"))).get("total", 0)
        )
        prev_count = prev_orders.count()

        revenue_growth_pct = round(((net_sales - prev_net) / prev_net * 100), 2) if prev_net > 0 else 0.0
        order_growth_pct = (
            round(((order_count - prev_count) / prev_count * 100), 2) if prev_count > 0 else 0.0
        )

        trunc = get_trunc_func(granularity)
        series_qs = (
            orders.annotate(period=trunc("order_date"))
            .values("period")
            .annotate(
                orders=Count("id"),
                gross_sales=Coalesce(Sum("gross_amount"), Decimal("0.00")),
                discounts=Coalesce(Sum("discount_amount"), Decimal("0.00")),
                net_sales=Coalesce(Sum("net_amount"), Decimal("0.00")),
            )
            .order_by("period")
        )

        series = [
            {
                "period": row["period"].strftime("%Y-%m-%d") if row["period"] else "",
                "orders": row["orders"],
                "gross_sales": float(row["gross_sales"]),
                "discounts": float(row["discounts"]),
                "net_sales": float(row["net_sales"]),
            }
            for row in series_qs
        ]

        return Response(
            {
                "filters": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "granularity": granularity,
                },
                "summary": {
                    "order_count": order_count,
                    "gross_sales": float(totals["gross_sales"]),
                    "discounts": float(totals["discounts"]),
                    "tax": float(totals["tax"]),
                    "net_sales": round(net_sales, 2),
                    "refunds": float(refunds_total),
                    "returns_units": returns_units,
                    "cogs": float(cogs),
                    "gross_profit": round(gross_profit, 2),
                    "profit_margin_pct": profit_margin,
                    "average_order_value": aov,
                    "revenue_growth_pct": revenue_growth_pct,
                    "order_growth_pct": order_growth_pct,
                },
                "series": series,
            }
        )


class SalesExportView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("sales:export")]

    def get(self, request):
        business = request.user.business
        start_date, end_date = parse_date_range(request)
        orders = (
            Order.objects.filter(
                business=business,
                order_date__date__gte=start_date,
                order_date__date__lte=end_date,
            )
            .select_related("customer")
            .order_by("-order_date")
        )
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="sales_report.csv"'
        writer = csv.writer(response)
        writer.writerow(
            ["Order Number", "Date", "Customer", "Region", "Channel", "Status", "Gross", "Discount", "Net"]
        )
        for o in orders.iterator():
            writer.writerow(
                [
                    o.order_number,
                    o.order_date.strftime("%Y-%m-%d %H:%M"),
                    o.customer.full_name,
                    o.region,
                    o.channel,
                    o.status,
                    str(o.gross_amount),
                    str(o.discount_amount),
                    str(o.net_amount),
                ]
            )
        log_audit_event(
            business=business,
            actor=request.user,
            action="sales.exported",
            resource_type="Order",
            metadata={"start_date": start_date.isoformat(), "end_date": end_date.isoformat()},
            request=request,
        )
        return response
