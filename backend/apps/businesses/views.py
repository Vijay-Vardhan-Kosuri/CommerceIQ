from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasPermission

from .serializers import BusinessSerializer


class BusinessSettingsView(APIView):
    permission_classes = [permissions.IsAuthenticated, HasPermission("settings:view")]

    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH"):
            return [permissions.IsAuthenticated(), HasPermission("settings:manage")()]
        return super().get_permissions()

    def get(self, request):
        if not request.user.business:
            return Response({"detail": "No business associated with user."}, status=status.HTTP_404_NOT_FOUND)
        serializer = BusinessSerializer(request.user.business)
        return Response(serializer.data)

    def patch(self, request):
        if not request.user.business:
            return Response({"detail": "No business associated with user."}, status=status.HTTP_404_NOT_FOUND)
        serializer = BusinessSerializer(request.user.business, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        business = serializer.save()
        log_audit_event(
            business=business,
            actor=request.user,
            action="settings.updated",
            resource_type="Business",
            resource_id=str(business.id),
            metadata={"updated_fields": list(request.data.keys())},
            request=request,
        )
        return Response(serializer.data)
