from decimal import Decimal

from django.db.models import Sum

from apps.orders.models import Order


def test_order_sum_aggregation_matches_seed(business, seeded_data):
    total = Order.objects.filter(business=business).aggregate(s=Sum("net_amount"))["s"]
    assert total == Decimal("1800.00")
