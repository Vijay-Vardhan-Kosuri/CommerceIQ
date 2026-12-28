from decimal import Decimal

from django.utils import timezone

from apps.customers.models import Customer
from apps.orders.models import Order


def test_order_str_and_defaults(business):
    cust = Customer.objects.create(
        business=business, email="o@test.local", full_name="O User", acquired_at=timezone.now()
    )
    order = Order.objects.create(
        business=business,
        order_number="ORD-999",
        customer=cust,
        order_date=timezone.now(),
        gross_amount=Decimal("100.00"),
        net_amount=Decimal("90.00"),
    )
    assert str(order) == "ORD-999"
    assert order.status == Order.Status.DELIVERED
