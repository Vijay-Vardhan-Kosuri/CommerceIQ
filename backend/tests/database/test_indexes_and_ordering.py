from apps.orders.models import Order


def test_orders_default_ordering_descending_date(business, seeded_data):
    dates = list(Order.objects.filter(business=business).values_list("order_date", flat=True))
    assert dates == sorted(dates, reverse=True)
