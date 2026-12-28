from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets

from apps.rbac.permissions import HasPermission

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Immutable read-only viewset for audit logs."""

    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("audit:view")]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["action", "resource_type", "actor"]
    search_fields = ["action", "resource_type", "resource_id", "actor_email"]
    ordering_fields = ["created_at", "action"]
    ordering = ["-created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = AuditLog.objects.select_related("actor", "business")
        if user.is_super_admin:
            return qs
        return qs.filter(business=user.business)
