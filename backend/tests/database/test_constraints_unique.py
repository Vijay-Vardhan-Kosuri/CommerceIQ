from decimal import Decimal

import pytest
from django.db import IntegrityError

from apps.products.models import Product


def test_product_sku_unique_per_business(business):
    Product.objects.create(
        business=business, sku="UNQ-1", name="One", unit_cost=Decimal("1"), unit_price=Decimal("2")
    )
    with pytest.raises(IntegrityError):
        Product.objects.create(
            business=business, sku="UNQ-1", name="Two", unit_cost=Decimal("1"), unit_price=Decimal("2")
        )
