from decimal import Decimal

from apps.inventory.models import Inventory
from apps.products.models import Product


def test_inventory_available_quantity_never_negative(business):
    p = Product.objects.create(
        business=business,
        sku="INV-1",
        name="Stock Item",
        unit_cost=Decimal("5.00"),
        unit_price=Decimal("15.00"),
    )
    inv = Inventory.objects.create(business=business, product=p, quantity_on_hand=10, quantity_reserved=15)
    assert inv.available_quantity == 0
    inv.quantity_reserved = 4
    assert inv.available_quantity == 6
