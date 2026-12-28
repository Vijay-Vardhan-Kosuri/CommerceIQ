import csv

import pandas as pd
from django.db import transaction
from django.db.models import Avg, Count, Sum
from django.http import HttpResponse
from django.utils.text import slugify
from ml.segmentation.rfm import RFMConfig, compute_rfm_dataframe
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.orders.models import Order
from apps.rbac.permissions import HasPermission

from .models import CustomerSegment, CustomerSegmentAssignment


class SegmentationSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("segmentation:view")]

    def get(self, request):
        business = request.user.business
        assignments = CustomerSegmentAssignment.objects.filter(business=business).select_related(
            "segment", "customer"
        )
        dist = list(
            assignments.values("segment__id", "segment__name", "segment__code")
            .annotate(
                customer_count=Count("id"),
                total_revenue=Sum("monetary_value"),
                avg_monetary=Avg("monetary_value"),
                avg_frequency=Avg("frequency_count"),
                avg_recency=Avg("recency_days"),
            )
            .order_by("-total_revenue")
        )
        rows = [
            {
                "id": a.id,
                "customer_id": a.customer_id,
                "customer_name": a.customer.full_name,
                "customer_email": a.customer.email,
                "segment_name": a.segment.name,
                "recency_days": a.recency_days,
                "frequency_count": a.frequency_count,
                "monetary_value": float(a.monetary_value),
                "rfm_score": a.rfm_score,
            }
            for a in assignments[:100]
        ]
        return Response(
            {
                "total_segmented": assignments.count(),
                "segments": [
                    {
                        "id": d["segment__id"],
                        "name": d["segment__name"],
                        "code": d["segment__code"],
                        "customer_count": d["customer_count"],
                        "total_revenue": float(d["total_revenue"] or 0),
                        "avg_monetary": round(float(d["avg_monetary"] or 0), 2),
                        "avg_frequency": round(float(d["avg_frequency"] or 0), 2),
                        "avg_recency": round(float(d["avg_recency"] or 0), 1),
                    }
                    for d in dist
                ],
                "assignments": rows,
            }
        )


class RunRFMSegmentationView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("segmentation:run")]

    @transaction.atomic
    def post(self, request):
        business = request.user.business
        cfg = RFMConfig(
            at_risk_recency_days=int(request.data.get("at_risk_recency_days", 60)),
            hibernating_recency_days=int(request.data.get("hibernating_recency_days", 120)),
            lost_recency_days=int(request.data.get("lost_recency_days", 180)),
        )

        orders_data = list(
            Order.objects.filter(business=business)
            .exclude(status="cancelled")
            .values("customer_id", "order_date", "net_amount")
        )
        if not orders_data:
            return Response(
                {"detail": "No order data available to run RFM segmentation."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        df = pd.DataFrame(orders_data)
        rfm_df = compute_rfm_dataframe(df, config=cfg)

        CustomerSegmentAssignment.objects.filter(business=business).delete()
        segment_cache: dict[str, CustomerSegment] = {}
        assignments_to_create = []

        for row in rfm_df.to_dict(orient="records"):
            seg_name = row["segment_name"]
            if seg_name not in segment_cache:
                seg_obj, _ = CustomerSegment.objects.get_or_create(
                    business=business,
                    code=slugify(seg_name),
                    defaults={"name": seg_name},
                )
                segment_cache[seg_name] = seg_obj

            assignments_to_create.append(
                CustomerSegmentAssignment(
                    business=business,
                    customer_id=int(row["customer_id"]),
                    segment=segment_cache[seg_name],
                    recency_days=int(row["recency_days"]),
                    frequency_count=int(row["frequency_count"]),
                    monetary_value=round(float(row["monetary_value"]), 2),
                    r_score=int(row["r_score"]),
                    f_score=int(row["f_score"]),
                    m_score=int(row["m_score"]),
                    rfm_score=str(row["rfm_score"]),
                )
            )

        CustomerSegmentAssignment.objects.bulk_create(assignments_to_create)
        log_audit_event(
            business=business,
            actor=request.user,
            action="segmentation.executed",
            resource_type="CustomerSegment",
            metadata={"customers_segmented": len(assignments_to_create)},
            request=request,
        )
        return Response(
            {
                "detail": "RFM segmentation completed successfully.",
                "customers_segmented": len(assignments_to_create),
                "segments_created": len(segment_cache),
            }
        )


class SegmentationExportView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("customers:export")]

    def get(self, request):
        business = request.user.business
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="rfm_segments.csv"'
        writer = csv.writer(response)
        writer.writerow(
            ["Customer ID", "Name", "Email", "Segment", "Recency Days", "Frequency", "Monetary", "RFM Score"]
        )
        for a in CustomerSegmentAssignment.objects.filter(business=business).select_related(
            "customer", "segment"
        ):
            writer.writerow(
                [
                    a.customer_id,
                    a.customer.full_name,
                    a.customer.email,
                    a.segment.name,
                    a.recency_days,
                    a.frequency_count,
                    str(a.monetary_value),
                    a.rfm_score,
                ]
            )
        return response
