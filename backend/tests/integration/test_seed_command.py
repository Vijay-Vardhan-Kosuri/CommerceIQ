from django.core.management import call_command

from apps.businesses.models import Business
from apps.products.models import Product


def test_seed_demo_data_command_runs_cleanly(db):
    call_command("seed_demo_data", days=20)
    biz = Business.objects.get(slug="acme-commerce-group")
    assert Product.objects.filter(business=biz).count() == 12
