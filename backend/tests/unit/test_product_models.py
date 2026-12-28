from decimal import Decimal

from apps.products.models import Product


def test_product_unit_margin_calculation(business):
    p = Product.objects.create(
        business=business,
        sku="UNIT-1",
        name="Unit Test Item",
        unit_cost=Decimal("30.00"),
        unit_price=Decimal("75.50"),
    )
    assert p.unit_margin == Decimal("45.50")
    assert str(p) == "UNIT-1 - Unit Test Item"
