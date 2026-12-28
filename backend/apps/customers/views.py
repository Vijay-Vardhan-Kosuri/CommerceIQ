import csv
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Max, Min, Sum
from django.db.models.functions import Coalesce
from django.http import HttpResponse
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.orders.models import Order
from apps.rbac.permissions import HasPermission

from .models import Customer, MarketingCampaign
from .serializers import CustomerSerializer, MarketingCampaignSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("customers:view")]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["region", "country", "is_active"]
    search_fields = ["full_name", "email", "external_id", "city"]
    ordering_fields = ["acquired_at", "full_name", "created_at"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("customers:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        return Customer.objects.filter(business=self.request.user.business).prefetch_related("addresses")

    def perform_create(self, serializer):
        serializer.save(business=self.request.user.business)


class MarketingCampaignViewSet(viewsets.ModelViewSet):
    serializer_class = MarketingCampaignSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("customers:view")]
    pagination_class = None

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("customers:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        return MarketingCampaign.objects.filter(business=self.request.user.business)

    def perform_create(self, serializer):
        serializer.save(business=self.request.user.business)


class CustomerAnalyticsView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("customers:view")]

    def get(self, request):
        business = request.user.business
        now = timezone.now()
        churn_cutoff = now - timedelta(days=90)

        customers = Customer.objects.filter(business=business)
        total_customers = customers.count()

        orders_qs = Order.objects.filter(business=business).exclude(status="cancelled")
        customer_stats = list(
            orders_qs.values(
                "customer_id",
                "customer__full_name",
                "customer__email",
                "customer__region",
                "customer__acquired_at",
            )
            .annotate(
                order_count=Count("id"),
                total_spent=Coalesce(Sum("net_amount"), Decimal("0.00")),
                first_order=Min("order_date"),
                last_order=Max("order_date"),
            )
            .order_by("-total_spent")
        )

        new_customers = 0
        returning_customers = 0
        churned_customers = 0
        total_orders = 0
        total_revenue = 0.0

        cohort_buckets: dict[str, dict[str, int]] = defaultdict(lambda: {"acquired": 0, "retained": 0})

        for row in customer_stats:
            cnt = row["order_count"]
            spent = float(row["total_spent"])
            total_orders += cnt
            total_revenue += spent
            if cnt == 1:
                new_customers += 1
            elif cnt > 1:
                returning_customers += 1
            if row["last_order"] and row["last_order"] < churn_cutoff:
                churned_customers += 1

            if row["customer__acquired_at"]:
                cohort_key = row["customer__acquired_at"].strftime("%Y-%m")
                cohort_buckets[cohort_key]["acquired"] += 1
                if cnt > 1:
                    cohort_buckets[cohort_key]["retained"] += 1

        active_buying_customers = len(customer_stats)
        avg_purchase_frequency = (
            round(total_orders / active_buying_customers, 2) if active_buying_customers else 0.0
        )
        avg_customer_spending = (
            round(total_revenue / active_buying_customers, 2) if active_buying_customers else 0.0
        )
        retention_rate = (
            round((returning_customers / active_buying_customers * 100), 2)
            if active_buying_customers
            else 0.0
        )
        churn_rate = (
            round((churned_customers / active_buying_customers * 100), 2) if active_buying_customers else 0.0
        )
        avg_clv = round(avg_customer_spending * max(avg_purchase_frequency, 1.0), 2)

        geo_distribution = list(
            customers.values("region", "country")
            .annotate(customer_count=Count("id"))
            .order_by("-customer_count")
        )

        cohorts = [
            {
                "cohort": k,
                "acquired": v["acquired"],
                "retained": v["retained"],
                "retention_rate_pct": round(
                    (v["retained"] / v["acquired"] * 100) if v["acquired"] else 0.0, 2
                ),
            }
            for k, v in sorted(cohort_buckets.items())
        ]

        top_customers = [
            {
                "customer_id": r["customer_id"],
                "full_name": r["customer__full_name"],
                "email": r["customer__email"],
                "region": r["customer__region"],
                "order_count": r["order_count"],
                "total_spent": float(r["total_spent"]),
                "last_order": r["last_order"].isoformat() if r["last_order"] else None,
            }
            for r in customer_stats[:20]
        ]

        from rest_framework.response import Response

        return Response(
            {
                "summary": {
                    "total_customers": total_customers,
                    "active_buying_customers": active_buying_customers,
                    "new_customers": new_customers,
                    "returning_customers": returning_customers,
                    "avg_purchase_frequency": avg_purchase_frequency,
                    "avg_customer_spending": avg_customer_spending,
                    "retention_rate_pct": retention_rate,
                    "churn_rate_pct": churn_rate,
                    "estimated_clv": avg_clv,
                },
                "geo_distribution": geo_distribution,
                "cohorts": cohorts,
                "top_customers": top_customers,
            }
        )


class CustomerExportView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("customers:export")]

    def get(self, request):
        business = request.user.business
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="customers_export.csv"'
        writer = csv.writer(response)
        writer.writerow(["ID", "Email", "Full Name", "Country", "Region", "City", "Acquired At", "Active"])
        for c in Customer.objects.filter(business=business).iterator():
            writer.writerow(
                [
                    c.id,
                    c.email,
                    c.full_name,
                    c.country,
                    c.region,
                    c.city,
                    c.acquired_at.isoformat(),
                    c.is_active,
                ]
            )

        log_audit_event(
            business=business,
            actor=request.user,
            action="customers.exported",
            resource_type="Customer",
            request=request,
        )
        return response
