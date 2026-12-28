from decimal import Decimal

import pytest
from django.db import transaction

from apps.products.models import Product


def test_atomic_transaction_rolls_back_on_exception(business):
    with pytest.raises(RuntimeError):
        with transaction.atomic():
            Product.objects.create(
                business=business, sku="TX-1", name="TX", unit_cost=Decimal("1"), unit_price=Decimal("2")
            )
            raise RuntimeError("Force rollback")
    assert not Product.objects.filter(sku="TX-1").exists()
