from django.db.models import Q
from django.utils import timezone
from rest_framework import permissions, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.rbac.permissions import HasPermission

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "alert_type", "severity", "title", "message", "is_read", "read_at", "created_at"]
        read_only_fields = ["id", "alert_type", "severity", "title", "message", "created_at"]


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("notifications:view")]

    def get_permissions(self):
        if self.action in ("mark_read", "mark_all_read", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("notifications:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        user = self.request.user
        return Notification.objects.filter(business=user.business).filter(Q(user__isnull=True) | Q(user=user))

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.is_read = True
        notif.read_at = timezone.now()
        notif.save(update_fields=["is_read", "read_at"])
        return Response(NotificationSerializer(notif).data)

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        updated = self.get_queryset().filter(is_read=False).update(is_read=True, read_at=timezone.now())
        return Response({"marked_read": updated})
