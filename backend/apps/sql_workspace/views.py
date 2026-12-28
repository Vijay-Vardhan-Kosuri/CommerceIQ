import csv

from django.http import HttpResponse
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasPermission

from .models import QueryExecutionLog, SavedQuery
from .serializers import QueryExecutionLogSerializer, SavedQuerySerializer
from .validator import ALLOWED_TABLES, SQLValidationError, execute_analytical_query


class SavedQueryViewSet(viewsets.ModelViewSet):
    serializer_class = SavedQuerySerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("sql:view")]
    pagination_class = None

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("sql:execute")()]
        return super().get_permissions()

    def get_queryset(self):
        return SavedQuery.objects.filter(business=self.request.user.business).select_related("owner")

    def perform_create(self, serializer):
        serializer.save(business=self.request.user.business, owner=self.request.user)


class QueryHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("sql:view")]

    def get(self, request):
        logs = QueryExecutionLog.objects.filter(business=request.user.business).select_related("user")[:50]
        return Response(QueryExecutionLogSerializer(logs, many=True).data)


class AllowedSchemaView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("sql:view")]

    def get(self, request):
        return Response({"allowed_tables": sorted(ALLOWED_TABLES)})


class ExecuteSQLView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("sql:execute")]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "sql_workspace"

    def post(self, request):
        sql_text = request.data.get("sql_text", "")
        business = request.user.business
        try:
            result = execute_analytical_query(sql_text, business.id)
            QueryExecutionLog.objects.create(
                business=business,
                user=request.user,
                sql_text=sql_text,
                status="success",
                row_count=result["row_count"],
                execution_time_ms=result["execution_time_ms"],
            )
            log_audit_event(
                business=business,
                actor=request.user,
                action="sql.executed",
                resource_type="SQLWorkspace",
                metadata={"row_count": result["row_count"], "execution_time_ms": result["execution_time_ms"]},
                request=request,
            )
            return Response(result)
        except SQLValidationError as exc:
            QueryExecutionLog.objects.create(
                business=business,
                user=request.user,
                sql_text=sql_text,
                status="rejected",
                error_message=str(exc),
            )
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as exc:
            QueryExecutionLog.objects.create(
                business=business,
                user=request.user,
                sql_text=sql_text,
                status="error",
                error_message=str(exc),
            )
            return Response({"detail": f"Query execution failed: {exc}"}, status=status.HTTP_400_BAD_REQUEST)


class ExportSQLResultView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("sql:export")]

    def post(self, request):
        sql_text = request.data.get("sql_text", "")
        try:
            result = execute_analytical_query(sql_text, request.user.business.id)
        except SQLValidationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="sql_query_results.csv"'
        writer = csv.writer(response)
        writer.writerow(result["columns"])
        for row in result["rows"]:
            writer.writerow([row.get(col, "") for col in result["columns"]])
        return response
