from __future__ import annotations

import io

import pandas as pd
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.customers.models import Customer
from apps.inventory.models import Inventory
from apps.notifications.models import Notification
from apps.products.models import Brand, Product, ProductCategory
from apps.rbac.permissions import HasPermission

from .models import DataImportJob, Dataset

REQUIRED_COLUMNS = {
    "products": {"sku", "name", "unit_price", "unit_cost"},
    "customers": {"email", "full_name"},
}


class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = ["id", "name", "entity_type", "source_filename", "row_count", "columns_json", "created_at"]


class DataImportJobSerializer(serializers.ModelSerializer):
    dataset_name = serializers.CharField(source="dataset.name", read_only=True)

    class Meta:
        model = DataImportJob
        fields = [
            "id",
            "dataset",
            "dataset_name",
            "entity_type",
            "status",
            "total_rows",
            "imported_rows",
            "duplicate_rows",
            "error_rows",
            "errors_json",
            "created_at",
        ]


def _read_uploaded_dataframe(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    raw = uploaded_file.read()
    if name.endswith(".csv"):
        return pd.read_csv(io.BytesIO(raw))
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(raw))
    raise ValueError("Unsupported file format. Upload a .csv or .xlsx file.")


class DataPreviewAndImportView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("datasets:import")]
    parser_classes = [MultiPartParser]

    def post(self, request):
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response({"detail": "No file uploaded."}, status=status.HTTP_400_BAD_REQUEST)

        entity_type = request.data.get("entity_type", "products")
        if entity_type not in REQUIRED_COLUMNS:
            return Response(
                {"detail": f"Unsupported entity_type. Supported: {sorted(REQUIRED_COLUMNS)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        dry_run = str(request.data.get("dry_run", "false")).lower() == "true"
        try:
            df = _read_uploaded_dataframe(uploaded)
        except Exception as exc:
            return Response({"detail": f"Failed to parse file: {exc}"}, status=status.HTTP_400_BAD_REQUEST)

        df.columns = [str(c).strip().lower() for c in df.columns]
        missing_cols = REQUIRED_COLUMNS[entity_type] - set(df.columns)
        if missing_cols:
            return Response(
                {"detail": f"Missing required columns: {sorted(missing_cols)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        preview_rows = df.head(10).fillna("").to_dict(orient="records")
        missing_values = {col: int(df[col].isna().sum()) for col in df.columns if df[col].isna().sum() > 0}

        if dry_run:
            return Response(
                {
                    "status": "preview",
                    "entity_type": entity_type,
                    "total_rows": len(df),
                    "columns": list(df.columns),
                    "missing_values": missing_values,
                    "preview": preview_rows,
                }
            )

        business = request.user.business
        dataset = Dataset.objects.create(
            business=business,
            name=request.data.get("name") or uploaded.name,
            entity_type=entity_type,
            source_filename=uploaded.name,
            row_count=len(df),
            columns_json=list(df.columns),
            uploaded_by=request.user,
        )

        errors = []
        created_ids = []
        duplicates = 0

        try:
            with transaction.atomic():
                if entity_type == "products":
                    for idx, row in df.iterrows():
                        sku = str(row.get("sku", "")).strip()
                        name = str(row.get("name", "")).strip()
                        if not sku or not name:
                            errors.append({"row": int(idx) + 2, "error": "Missing sku or name"})
                            continue
                        if Product.objects.filter(business=business, sku=sku).exists():
                            duplicates += 1
                            continue
                        cat = None
                        if row.get("category"):
                            cat_name = str(row["category"]).strip()
                            cat, _ = ProductCategory.objects.get_or_create(
                                business=business, slug=slugify(cat_name), defaults={"name": cat_name}
                            )
                        brand = None
                        if row.get("brand"):
                            b_name = str(row["brand"]).strip()
                            brand, _ = Brand.objects.get_or_create(
                                business=business, slug=slugify(b_name), defaults={"name": b_name}
                            )
                        prod = Product.objects.create(
                            business=business,
                            sku=sku,
                            name=name,
                            category=cat,
                            brand=brand,
                            unit_price=float(row["unit_price"]),
                            unit_cost=float(row["unit_cost"]),
                            reorder_point=int(row.get("reorder_point", 20) or 20),
                        )
                        Inventory.objects.get_or_create(
                            business=business,
                            product=prod,
                            defaults={"quantity_on_hand": int(row.get("stock", 50) or 50)},
                        )
                        created_ids.append(prod.id)

                elif entity_type == "customers":
                    for idx, row in df.iterrows():
                        email = str(row.get("email", "")).strip().lower()
                        full_name = str(row.get("full_name", "")).strip()
                        if not email or not full_name or "@" not in email:
                            errors.append({"row": int(idx) + 2, "error": "Invalid email or full_name"})
                            continue
                        if Customer.objects.filter(business=business, email=email).exists():
                            duplicates += 1
                            continue
                        cust = Customer.objects.create(
                            business=business,
                            email=email,
                            full_name=full_name,
                            country=str(row.get("country", "United States") or "United States"),
                            region=str(row.get("region", "North America") or "North America"),
                            city=str(row.get("city", "") or ""),
                            acquired_at=timezone.now(),
                        )
                        created_ids.append(cust.id)

                if errors and not created_ids:
                    raise ValueError("All rows failed validation; transaction rolled back.")

                job = DataImportJob.objects.create(
                    business=business,
                    dataset=dataset,
                    entity_type=entity_type,
                    status=DataImportJob.Status.COMPLETED,
                    total_rows=len(df),
                    imported_rows=len(created_ids),
                    duplicate_rows=duplicates,
                    error_rows=len(errors),
                    errors_json=errors[:50],
                    created_ids_json=created_ids,
                    triggered_by=request.user,
                )
        except Exception as exc:
            job = DataImportJob.objects.create(
                business=business,
                dataset=dataset,
                entity_type=entity_type,
                status=DataImportJob.Status.FAILED,
                total_rows=len(df),
                error_rows=len(errors) or len(df),
                errors_json=errors[:50] or [{"error": str(exc)}],
                triggered_by=request.user,
            )
            Notification.objects.create(
                business=business,
                alert_type="import_failed",
                severity="critical",
                title=f"Data import failed: {uploaded.name}",
                message=str(exc),
            )
            return Response(DataImportJobSerializer(job).data, status=status.HTTP_400_BAD_REQUEST)

        Notification.objects.create(
            business=business,
            alert_type="import_completed",
            severity="info",
            title=f"Data import completed: {uploaded.name}",
            message=f"Imported {len(created_ids)} {entity_type} records ({duplicates} duplicates skipped).",
        )
        log_audit_event(
            business=business,
            actor=request.user,
            action="data.imported",
            resource_type="DataImportJob",
            resource_id=str(job.id),
            metadata={"entity_type": entity_type, "imported": len(created_ids)},
            request=request,
        )
        return Response(DataImportJobSerializer(job).data, status=status.HTTP_201_CREATED)


class DatasetViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DatasetSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("datasets:view")]

    def get_queryset(self):
        return Dataset.objects.filter(business=self.request.user.business)


class DataImportJobViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DataImportJobSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("datasets:view")]

    def get_queryset(self):
        return DataImportJob.objects.filter(business=self.request.user.business).select_related("dataset")

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def rollback(self, request, pk=None):
        if not request.user.is_super_admin and not request.user.has_perm_code("datasets:manage"):
            return Response(
                {"detail": "Missing permission: datasets:manage"}, status=status.HTTP_403_FORBIDDEN
            )
        job = self.get_object()
        if job.status != DataImportJob.Status.COMPLETED:
            return Response(
                {"detail": "Only completed jobs can be rolled back."}, status=status.HTTP_400_BAD_REQUEST
            )

        ids = job.created_ids_json or []
        if job.entity_type == "products" and ids:
            Product.objects.filter(business=request.user.business, id__in=ids).delete()
        elif job.entity_type == "customers" and ids:
            Customer.objects.filter(business=request.user.business, id__in=ids).delete()

        job.status = DataImportJob.Status.ROLLED_BACK
        job.save(update_fields=["status"])
        log_audit_event(
            business=request.user.business,
            actor=request.user,
            action="data.import_rolled_back",
            resource_type="DataImportJob",
            resource_id=str(job.id),
            request=request,
        )
        return Response(DataImportJobSerializer(job).data)
