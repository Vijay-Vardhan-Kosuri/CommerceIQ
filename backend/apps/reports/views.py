from __future__ import annotations

import csv
import io
from decimal import Decimal

import openpyxl
from django.db.models import Count, Sum
from django.db.models.functions import Coalesce
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.customers.models import Customer
from apps.forecasting.models import ForecastingRun
from apps.inventory.models import Inventory
from apps.orders.models import Order
from apps.products.models import Product
from apps.rbac.permissions import HasPermission

from .models import Report, ReportSchedule


class ReportScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportSchedule
        fields = [
            "id",
            "report",
            "frequency",
            "export_format",
            "recipients_json",
            "is_active",
            "last_run_at",
            "created_at",
        ]
        read_only_fields = ["id", "last_run_at", "created_at"]


class ReportSerializer(serializers.ModelSerializer):
    created_by_email = serializers.CharField(source="created_by.email", read_only=True, default="")
    schedules = ReportScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = Report
        fields = [
            "id",
            "name",
            "report_type",
            "description",
            "filters_json",
            "payload_json",
            "is_published",
            "created_by_email",
            "schedules",
            "created_at",
        ]
        read_only_fields = ["id", "payload_json", "created_by_email", "created_at"]


def _build_report_rows(business, report_type: str, filters_json: dict) -> tuple[list[str], list[list]]:
    if report_type in ("sales", "revenue", "custom"):
        qs = Order.objects.filter(business=business).exclude(status="cancelled")
        if filters_json.get("region"):
            qs = qs.filter(region__iexact=filters_json["region"])
        rows = list(
            qs.values("region", "channel")
            .annotate(
                orders=Count("id"),
                gross=Coalesce(Sum("gross_amount"), Decimal("0.00")),
                net=Coalesce(Sum("net_amount"), Decimal("0.00")),
            )
            .order_by("-net")
        )
        return ["Region", "Channel", "Orders", "Gross Sales", "Net Sales"], [
            [r["region"], r["channel"], r["orders"], float(r["gross"]), float(r["net"])] for r in rows
        ]

    if report_type == "product":
        products = Product.objects.filter(business=business).select_related("category", "brand")[:200]
        return ["SKU", "Name", "Category", "Brand", "Unit Cost", "Unit Price"], [
            [
                p.sku,
                p.name,
                p.category.name if p.category else "",
                p.brand.name if p.brand else "",
                float(p.unit_cost),
                float(p.unit_price),
            ]
            for p in products
        ]

    if report_type == "customer":
        customers = Customer.objects.filter(business=business)[:200]
        return ["Full Name", "Email", "Country", "Region", "City"], [
            [c.full_name, c.email, c.country, c.region, c.city] for c in customers
        ]

    if report_type == "inventory":
        invs = Inventory.objects.filter(business=business).select_related("product")[:200]
        return ["SKU", "Product", "On Hand", "Reserved", "Available", "Reorder Point"], [
            [
                i.product.sku,
                i.product.name,
                i.quantity_on_hand,
                i.quantity_reserved,
                i.available_quantity,
                i.product.reorder_point,
            ]
            for i in invs
        ]

    runs = ForecastingRun.objects.filter(business=business).select_related("model")[:20]
    return ["Model", "Algorithm", "Horizon Days", "MAE", "RMSE", "MAPE"], [
        [r.model.name, r.model.algorithm, r.horizon_days, r.mae, r.rmse, r.mape] for r in runs
    ]


class ReportViewSet(viewsets.ModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("reports:view")]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "schedule"):
            return [permissions.IsAuthenticated(), HasPermission("reports:create")()]
        if self.action == "export":
            return [permissions.IsAuthenticated(), HasPermission("reports:export")()]
        return super().get_permissions()

    def get_queryset(self):
        return (
            Report.objects.filter(business=self.request.user.business)
            .select_related("created_by")
            .prefetch_related("schedules")
        )

    def perform_create(self, serializer):
        business = self.request.user.business
        report_type = serializer.validated_data.get("report_type", "sales")
        filters_json = serializer.validated_data.get("filters_json", {})
        headers, rows = _build_report_rows(business, report_type, filters_json)
        report = serializer.save(
            business=business,
            created_by=self.request.user,
            payload_json={"headers": headers, "rows": rows},
        )
        log_audit_event(
            business=business,
            actor=self.request.user,
            action="reports.created",
            resource_type="Report",
            resource_id=str(report.id),
            metadata={"report_type": report_type, "name": report.name},
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def schedule(self, request, pk=None):
        report = self.get_object()
        sched = ReportSchedule.objects.create(
            business=request.user.business,
            report=report,
            frequency=request.data.get("frequency", "weekly"),
            export_format=request.data.get("export_format", "pdf"),
            recipients_json=request.data.get("recipients_json", []),
        )
        return Response(ReportScheduleSerializer(sched).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def export(self, request, pk=None):
        report = self.get_object()
        fmt = request.query_params.get("export_format", "csv").lower()
        payload = report.payload_json or {}
        headers = payload.get("headers", [])
        rows = payload.get("rows", [])

        log_audit_event(
            business=request.user.business,
            actor=request.user,
            action="reports.exported",
            resource_type="Report",
            resource_id=str(report.id),
            metadata={"format": fmt},
            request=request,
        )

        if fmt == "csv":
            response = HttpResponse(content_type="text/csv")
            response["Content-Disposition"] = f'attachment; filename="report_{report.id}.csv"'
            writer = csv.writer(response)
            writer.writerow(headers)
            for row in rows:
                writer.writerow(row)
            return response

        if fmt in ("xlsx", "excel"):
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = report.report_type.title()
            ws.append(headers)
            for row in rows:
                ws.append(row)
            buf = io.BytesIO()
            wb.save(buf)
            buf.seek(0)
            response = HttpResponse(
                buf.getvalue(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            response["Content-Disposition"] = f'attachment; filename="report_{report.id}.xlsx"'
            return response

        if fmt == "pdf":
            buf = io.BytesIO()
            pdf = canvas.Canvas(buf, pagesize=letter)
            pdf.setFont("Helvetica-Bold", 14)
            pdf.drawString(40, 750, f"E-Commerce Analytics Report: {report.name}")
            pdf.setFont("Helvetica", 10)
            pdf.drawString(
                40,
                732,
                f"Type: {report.report_type} | Generated: {report.created_at.strftime('%Y-%m-%d %H:%M')}",
            )
            y = 700
            pdf.setFont("Helvetica-Bold", 9)
            pdf.drawString(40, y, " | ".join(str(h) for h in headers))
            y -= 16
            pdf.setFont("Helvetica", 9)
            for row in rows[:35]:
                pdf.drawString(40, y, " | ".join(str(c) for c in row)[:95])
                y -= 14
                if y < 50:
                    pdf.showPage()
                    y = 750
            pdf.save()
            buf.seek(0)
            response = HttpResponse(buf.getvalue(), content_type="application/pdf")
            response["Content-Disposition"] = f'attachment; filename="report_{report.id}.pdf"'
            return response

        return Response(
            {"detail": "Unsupported format. Use csv, xlsx, or pdf."}, status=status.HTTP_400_BAD_REQUEST
        )
