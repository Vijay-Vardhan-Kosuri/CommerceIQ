from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets

from apps.rbac.permissions import HasPermission

from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission("orders:view")]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status", "region", "channel", "customer"]
    search_fields = ["order_number", "customer__full_name", "customer__email"]
    ordering_fields = ["order_date", "net_amount", "created_at"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), HasPermission("orders:manage")()]
        return super().get_permissions()

    def get_queryset(self):
        return (
            Order.objects.filter(business=self.request.user.business)
            .select_related("customer")
            .prefetch_related("items__product")
        )

    def perform_create(self, serializer):
        serializer.save(business=self.request.user.business)
