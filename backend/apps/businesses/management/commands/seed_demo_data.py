from __future__ import annotations

import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import User
from apps.businesses.models import Business
from apps.customers.models import Customer, MarketingCampaign
from apps.inventory.models import Inventory, InventoryMovement
from apps.notifications.models import Notification
from apps.orders.models import Order, OrderItem, Payment, Refund, Return
from apps.products.models import Brand, Product, ProductCategory, Supplier
from apps.rbac.constants import seed_rbac_defaults
from apps.rbac.models import UserRole
from apps.sql_workspace.models import SavedQuery


class Command(BaseCommand):
    help = "Seed realistic demo e-commerce data, 8 RBAC roles, and demo users."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=120, help="Days of historical orders to generate")

    @transaction.atomic
    def handle(self, *args, **options):
        days = options["days"]
        roles_map = seed_rbac_defaults()

        business, _ = Business.objects.get_or_create(
            slug="acme-commerce-group",
            defaults={
                "name": "Acme Commerce Group",
                "industry": "Omnichannel Retail & Electronics",
                "currency": "USD",
                "timezone": "UTC",
                "low_stock_threshold": 15,
            },
        )

        # Create demo users for key roles
        demo_accounts = [
            ("superadmin@ecom.local", "Super Admin", "super-admin", True),
            ("admin@ecom.local", "Business Admin", "business-admin", False),
            ("analyst@ecom.local", "Data Analyst", "data-analyst", False),
            ("inventory@ecom.local", "Inventory Manager", "inventory-manager", False),
            ("sales@ecom.local", "Sales Manager", "sales-manager", False),
            ("marketing@ecom.local", "Marketing Manager", "marketing-manager", False),
            ("viewer@ecom.local", "Executive Viewer", "viewer", False),
        ]

        primary_user = None
        for email, full_name, role_slug, is_super in demo_accounts:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "full_name": full_name,
                    "business": business,
                    "is_active": True,
                    "is_staff": is_super,
                    "is_superuser": is_super,
                    "is_email_verified": True,
                    "job_title": full_name,
                },
            )
            if created:
                user.set_password("DemoPass123!")
                user.save()
            UserRole.objects.get_or_create(user=user, role=roles_map[role_slug], business=business)
            if primary_user is None:
                primary_user = user

        if Product.objects.filter(business=business).exists():
            self.stdout.write(self.style.SUCCESS("Demo data already seeded. Skipping duplicate records."))
            return

        rng = random.Random(42)  # noqa: S311
        categories = {}
        for name in ["Electronics", "Home & Kitchen", "Apparel", "Fitness", "Accessories"]:
            categories[name], _ = ProductCategory.objects.get_or_create(
                business=business, slug=slugify(name), defaults={"name": name}
            )

        brands = {}
        for name in ["ApexTech", "NordicHome", "VeloWear", "PulseFit", "CraftGoods"]:
            brands[name], _ = Brand.objects.get_or_create(
                business=business, slug=slugify(name), defaults={"name": name}
            )

        suppliers = []
        for name, lead in [("Global Supply Co.", 5), ("Pacific Wholesale", 10), ("EuroDirect Logistics", 7)]:
            sup, _ = Supplier.objects.get_or_create(
                business=business,
                name=name,
                defaults={"lead_time_days": lead, "contact_email": f"orders@{slugify(name)}.com"},
            )
            suppliers.append(sup)

        catalog_specs = [
            (
                "SKU-1001",
                "Wireless Noise-Canceling Headphones",
                "Electronics",
                "ApexTech",
                85.00,
                199.00,
                25,
                120,
            ),
            ("SKU-1002", "4K USB-C Docking Station", "Electronics", "ApexTech", 55.00, 149.00, 20, 45),
            ("SKU-1003", "Smart Espresso Maker", "Home & Kitchen", "NordicHome", 120.00, 289.00, 15, 18),
            ("SKU-1004", "Ceramic Pour-Over Kettle", "Home & Kitchen", "NordicHome", 24.00, 68.00, 20, 80),
            ("SKU-1005", "Merino Running Jacket", "Apparel", "VeloWear", 42.00, 118.00, 25, 65),
            ("SKU-1006", "All-Weather Trail Sneakers", "Apparel", "VeloWear", 48.00, 135.00, 20, 12),
            ("SKU-1007", "Adjustable Dumbbell Set", "Fitness", "PulseFit", 95.00, 240.00, 10, 30),
            ("SKU-1008", "Smart Heart-Rate Band", "Fitness", "PulseFit", 35.00, 99.00, 25, 95),
            ("SKU-1009", "Leather Laptop Sleeve", "Accessories", "CraftGoods", 18.00, 54.00, 30, 140),
            ("SKU-1010", "Modular Travel Backpack", "Accessories", "CraftGoods", 38.00, 110.00, 20, 8),
            ("SKU-1011", "Mechanical Tactile Keyboard", "Electronics", "ApexTech", 45.00, 129.00, 20, 55),
            ("SKU-1012", "Air Purifier HEPA Pro", "Home & Kitchen", "NordicHome", 75.00, 189.00, 15, 0),
        ]

        products = []
        for sku, name, cat_name, brand_name, cost, price, reorder_pt, stock in catalog_specs:
            prod = Product.objects.create(
                business=business,
                sku=sku,
                name=name,
                category=categories[cat_name],
                brand=brands[brand_name],
                supplier=rng.choice(suppliers),
                unit_cost=Decimal(str(cost)),
                unit_price=Decimal(str(price)),
                reorder_point=reorder_pt,
                safety_stock=max(5, reorder_pt // 2),
            )
            inv = Inventory.objects.create(
                business=business,
                product=prod,
                quantity_on_hand=stock,
                quantity_reserved=rng.randint(0, min(5, stock)),
                warehouse_location="North Hub",
                last_restocked_at=timezone.now() - timedelta(days=rng.randint(3, 25)),
            )
            InventoryMovement.objects.create(
                inventory=inv,
                movement_type="restock",
                quantity_delta=stock,
                reference="INITIAL-SEED",
            )
            products.append(prod)

        regions = [
            ("North America", "United States", "New York"),
            ("North America", "Canada", "Toronto"),
            ("Europe", "United Kingdom", "London"),
            ("Europe", "Germany", "Berlin"),
            ("Asia Pacific", "Singapore", "Singapore"),
            ("Asia Pacific", "Australia", "Sydney"),
        ]

        now = timezone.now()
        customers = []
        for idx in range(1, 81):
            region, country, city = rng.choice(regions)
            acq_days_ago = rng.randint(15, days + 30)
            cust = Customer.objects.create(
                business=business,
                external_id=f"CUST-{1000 + idx}",
                email=f"customer{idx}@example.com",
                full_name=f"Customer {idx:02d}",
                country=country,
                region=region,
                city=city,
                acquired_at=now - timedelta(days=acq_days_ago),
            )
            customers.append(cust)

        MarketingCampaign.objects.create(
            business=business,
            name="Q4 Omnichannel Growth",
            channel="Paid Search",
            budget=Decimal("15000.00"),
            start_date=(now - timedelta(days=60)).date(),
            end_date=(now + timedelta(days=30)).date(),
        )

        channels = ["web", "mobile_app", "marketplace"]
        order_counter = 1
        for day_offset in range(days, -1, -1):
            order_day = now - timedelta(days=day_offset)
            # Weekend boost + slight upward trend
            base_orders = 4 + (1 if order_day.weekday() >= 4 else 0) + ((days - day_offset) // 45)
            daily_count = rng.randint(max(2, base_orders - 2), base_orders + 3)

            for _ in range(daily_count):
                cust = rng.choice(customers)
                chosen_products = rng.sample(products, k=rng.randint(1, 3))
                gross = Decimal("0.00")
                discount = Decimal("0.00")
                order = Order.objects.create(
                    business=business,
                    order_number=f"ORD-{20260000 + order_counter}",
                    customer=cust,
                    status="delivered",
                    order_date=order_day,
                    region=cust.region,
                    channel=rng.choice(channels),
                    gross_amount=Decimal("0.00"),
                    discount_amount=Decimal("0.00"),
                    tax_amount=Decimal("0.00"),
                    net_amount=Decimal("0.00"),
                )
                order_counter += 1

                for prod in chosen_products:
                    qty = rng.randint(1, 3)
                    line_gross = prod.unit_price * qty
                    line_disc = (
                        (line_gross * Decimal("0.10")).quantize(Decimal("0.01"))
                        if rng.random() < 0.2
                        else Decimal("0.00")
                    )
                    line_total = line_gross - line_disc
                    OrderItem.objects.create(
                        order=order,
                        product=prod,
                        quantity=qty,
                        unit_price=prod.unit_price,
                        unit_cost=prod.unit_cost,
                        discount_amount=line_disc,
                        line_total=line_total,
                    )
                    gross += line_gross
                    discount += line_disc

                net = gross - discount
                tax = (net * Decimal("0.08")).quantize(Decimal("0.01"))
                order.gross_amount = gross
                order.discount_amount = discount
                order.tax_amount = tax
                order.net_amount = net
                order.save(update_fields=["gross_amount", "discount_amount", "tax_amount", "net_amount"])

                Payment.objects.create(
                    order=order,
                    method=rng.choice(["card", "apple_pay", "paypal"]),
                    status="captured",
                    amount=net + tax,
                    paid_at=order_day,
                )

                if rng.random() < 0.04:
                    Refund.objects.create(
                        order=order,
                        amount=(net * Decimal("0.5")).quantize(Decimal("0.01")),
                        reason="Customer partial return",
                        refunded_at=order_day + timedelta(days=2),
                    )
                    first_item = order.items.first()
                    if first_item:
                        Return.objects.create(
                            order_item=first_item,
                            quantity=1,
                            reason="Size/fit exchange",
                            returned_at=order_day + timedelta(days=2),
                        )

        SavedQuery.objects.create(
            business=business,
            owner=primary_user,
            name="Top 10 Products by Revenue",
            description="Ranks products by total net line revenue.",
            sql_text=(
                "SELECT p.sku, p.name, SUM(oi.quantity) AS units_sold, "
                "ROUND(SUM(oi.line_total), 2) AS total_revenue "
                "FROM order_items oi "
                "JOIN products p ON p.id = oi.product_id "
                "GROUP BY p.sku, p.name "
                "ORDER BY total_revenue DESC "
                "LIMIT 10"
            ),
        )
        SavedQuery.objects.create(
            business=business,
            owner=primary_user,
            name="Regional Revenue Breakdown",
            description="Aggregates order count and net revenue by region.",
            sql_text=(
                "SELECT region, COUNT(*) AS order_count, ROUND(SUM(net_amount), 2) AS net_revenue "
                "FROM orders "
                "GROUP BY region "
                "ORDER BY net_revenue DESC"
            ),
        )

        Notification.objects.create(
            business=business,
            alert_type="low_stock",
            severity="critical",
            title="Out of stock: SKU-1012",
            message="Air Purifier HEPA Pro has 0 units available. Immediate reorder recommended.",
        )
        Notification.objects.create(
            business=business,
            alert_type="low_stock",
            severity="warning",
            title="Low stock alert: SKU-1010",
            message="Modular Travel Backpack is below reorder point (8 units on hand vs 20 reorder point).",
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded Acme Commerce Group: {len(products)} products, {len(customers)} customers, {order_counter - 1} orders."
            )
        )
