from decimal import Decimal

from apps.products.models import Product


def test_business_scoped_queryset_isolation(business, other_business):
    Product.objects.create(
        business=business, sku="B1", name="B1", unit_cost=Decimal("1"), unit_price=Decimal("2")
    )
    Product.objects.create(
        business=other_business, sku="B2", name="B2", unit_cost=Decimal("1"), unit_price=Decimal("2")
    )
    assert Product.objects.filter(business=business).count() == 1
    assert Product.objects.filter(business=other_business).count() == 1
