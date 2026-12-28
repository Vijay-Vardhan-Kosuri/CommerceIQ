from django.utils import timezone

from apps.customers.models import Customer, CustomerAddress


def test_customer_and_address_creation(business):
    c = Customer.objects.create(
        business=business,
        email="c@test.local",
        full_name="Clara Kent",
        acquired_at=timezone.now(),
    )
    addr = CustomerAddress.objects.create(
        customer=c,
        street="100 Main St",
        city="Austin",
        postal_code="78701",
        country="United States",
        is_default=True,
    )
    assert c.addresses.count() == 1
    assert addr.is_default is True
    assert str(c) == "Clara Kent (c@test.local)"
