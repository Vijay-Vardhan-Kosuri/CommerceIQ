from apps.businesses.serializers import BusinessSerializer


def test_business_serializer_fields(business):
    data = BusinessSerializer(business).data
    assert data["name"] == business.name
    assert data["currency"] == "USD"
    assert "low_stock_threshold" in data
