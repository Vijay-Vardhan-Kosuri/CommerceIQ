from apps.businesses.models import Business


def test_business_slug_auto_generation(db):
    b1 = Business.objects.create(name="Alpha Store")
    b2 = Business.objects.create(name="Alpha Store")
    assert b1.slug == "alpha-store"
    assert b2.slug == "alpha-store-1"
    assert str(b1) == "Alpha Store"
