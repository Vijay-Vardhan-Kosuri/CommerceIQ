from apps.orders.models import OrderItem


def test_deleting_order_cascades_order_items(seeded_data):
    order = seeded_data["orders"][0]
    oid = order.id
    assert OrderItem.objects.filter(order_id=oid).exists()
    order.delete()
    assert not OrderItem.objects.filter(order_id=oid).exists()
