from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.businesses.models import Business
from apps.customers.models import Customer
from apps.inventory.models import Inventory
from apps.orders.models import Order, OrderItem, Payment, Refund, Return
from apps.products.models import Brand, Product, ProductCategory, Supplier
from apps.rbac.constants import seed_rbac_defaults
from apps.rbac.models import UserRole


@pytest.fixture
def rbac_roles(db):
    return seed_rbac_defaults()


@pytest.fixture
def business(db):
    return Business.objects.create(name="Test Commerce", slug="test-commerce", currency="USD")


@pytest.fixture
def other_business(db):
    return Business.objects.create(name="Other Commerce", slug="other-commerce", currency="EUR")


def _make_user(
    email: str, business: Business, role_slug: str, rbac_roles: dict, is_super: bool = False
) -> User:
    user = User.objects.create_user(
        email=email,
        password="TestPassword123!",
        full_name=role_slug.replace("-", " ").title(),
        business=business,
        is_email_verified=True,
        is_superuser=is_super,
        is_staff=is_super,
    )
    UserRole.objects.create(user=user, role=rbac_roles[role_slug], business=business)
    return user


@pytest.fixture
def super_admin(business, rbac_roles):
    return _make_user("super@test.local", business, "super-admin", rbac_roles, is_super=True)


@pytest.fixture
def business_admin(business, rbac_roles):
    return _make_user("badmin@test.local", business, "business-admin", rbac_roles)


@pytest.fixture
def analytics_manager(business, rbac_roles):
    return _make_user("amanager@test.local", business, "analytics-manager", rbac_roles)


@pytest.fixture
def data_analyst(business, rbac_roles):
    return _make_user("analyst@test.local", business, "data-analyst", rbac_roles)


@pytest.fixture
def inventory_manager(business, rbac_roles):
    return _make_user("inv@test.local", business, "inventory-manager", rbac_roles)


@pytest.fixture
def sales_manager(business, rbac_roles):
    return _make_user("sales@test.local", business, "sales-manager", rbac_roles)


@pytest.fixture
def marketing_manager(business, rbac_roles):
    return _make_user("mkt@test.local", business, "marketing-manager", rbac_roles)


@pytest.fixture
def viewer_user(business, rbac_roles):
    return _make_user("viewer@test.local", business, "viewer", rbac_roles)


@pytest.fixture
def other_business_admin(other_business, rbac_roles):
    return _make_user("other@test.local", other_business, "business-admin", rbac_roles)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, business_admin):
    api_client.force_authenticate(user=business_admin)
    return api_client


@pytest.fixture
def seeded_data(business):
    cat = ProductCategory.objects.create(business=business, name="Electronics", slug="electronics")
    brand = Brand.objects.create(business=business, name="ApexTech", slug="apextech")
    supplier = Supplier.objects.create(business=business, name="Global Supply", lead_time_days=5)
    p1 = Product.objects.create(
        business=business,
        sku="TST-001",
        name="Pro Headphones",
        category=cat,
        brand=brand,
        supplier=supplier,
        unit_cost=Decimal("50.00"),
        unit_price=Decimal("120.00"),
        reorder_point=15,
    )
    p2 = Product.objects.create(
        business=business,
        sku="TST-002",
        name="USB-C Hub",
        category=cat,
        brand=brand,
        supplier=supplier,
        unit_cost=Decimal("20.00"),
        unit_price=Decimal("60.00"),
        reorder_point=20,
    )
    inv1 = Inventory.objects.create(business=business, product=p1, quantity_on_hand=40)
    inv2 = Inventory.objects.create(business=business, product=p2, quantity_on_hand=8)

    now = timezone.now()
    c1 = Customer.objects.create(
        business=business,
        email="alice@cust.local",
        full_name="Alice Smith",
        country="United States",
        region="North America",
        city="New York",
        acquired_at=now - timedelta(days=45),
    )
    c2 = Customer.objects.create(
        business=business,
        email="bob@cust.local",
        full_name="Bob Jones",
        country="United Kingdom",
        region="Europe",
        city="London",
        acquired_at=now - timedelta(days=30),
    )

    orders = []
    for i in range(20):
        day = now - timedelta(days=i)
        cust = c1 if i % 2 == 0 else c2
        prod = p1 if i % 2 == 0 else p2
        order = Order.objects.create(
            business=business,
            order_number=f"ORD-T-{100 + i}",
            customer=cust,
            status="delivered",
            order_date=day,
            region=cust.region,
            channel="web",
            gross_amount=prod.unit_price,
            discount_amount=Decimal("0.00"),
            tax_amount=Decimal("5.00"),
            net_amount=prod.unit_price,
        )
        item = OrderItem.objects.create(
            order=order,
            product=prod,
            quantity=1,
            unit_price=prod.unit_price,
            unit_cost=prod.unit_cost,
            line_total=prod.unit_price,
        )
        Payment.objects.create(
            order=order, method="card", status="captured", amount=prod.unit_price, paid_at=day
        )
        if i == 0:
            Refund.objects.create(order=order, amount=Decimal("10.00"), reason="Partial", refunded_at=day)
            Return.objects.create(order_item=item, quantity=1, reason="Damaged", returned_at=day)
        orders.append(order)

    return {
        "category": cat,
        "brand": brand,
        "supplier": supplier,
        "products": [p1, p2],
        "inventories": [inv1, inv2],
        "customers": [c1, c2],
        "orders": orders,
    }
