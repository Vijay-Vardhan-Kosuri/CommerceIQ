from django.db.models import Q
from rest_framework import permissions, status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.audit.services import log_audit_event

from .models import Permission, Role
from .permissions import HasPermission
from .serializers import PermissionSerializer, RoleSerializer


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("roles:view")]
    pagination_class = None


class RoleViewSet(viewsets.ModelViewSet):
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("roles:view")]
    pagination_class = None

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("roles:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        user = self.request.user
        qs = Role.objects.prefetch_related("permissions")
        if user.is_super_admin:
            return qs
        return qs.filter(Q(is_system_role=True) | Q(business=user.business))

    def perform_create(self, serializer):
        user = self.request.user
        hierarchy = serializer.validated_data.get("hierarchy_level", 10)
        if not user.is_super_admin and hierarchy >= user.max_hierarchy_level:
            raise PermissionDenied("Cannot create a role with hierarchy equal to or above your own.")
        role = serializer.save(is_system_role=False, business=user.business)
        log_audit_event(
            business=user.business,
            actor=user,
            action="rbac.role_created",
            resource_type="Role",
            resource_id=str(role.id),
            metadata={"slug": role.slug, "hierarchy_level": role.hierarchy_level},
            request=self.request,
        )

    def perform_update(self, serializer):
        user = self.request.user
        role = self.get_object()
        if role.slug == "super-admin" and not user.is_super_admin:
            raise PermissionDenied("Only Super Admin can modify the Super Admin role.")
        if not user.is_super_admin and role.is_system_role:
            raise PermissionDenied("Only Super Admin can modify system roles.")
        updated = serializer.save()
        log_audit_event(
            business=user.business,
            actor=user,
            action="rbac.role_updated",
            resource_type="Role",
            resource_id=str(updated.id),
            metadata={"slug": updated.slug},
            request=self.request,
        )

    def destroy(self, request, *args, **kwargs):
        role = self.get_object()
        if role.is_system_role:
            return Response(
                {"detail": "System roles cannot be deleted."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        log_audit_event(
            business=request.user.business,
            actor=request.user,
            action="rbac.role_deleted",
            resource_type="Role",
            resource_id=str(role.id),
            metadata={"slug": role.slug},
            request=request,
        )
        return super().destroy(request, *args, **kwargs)
