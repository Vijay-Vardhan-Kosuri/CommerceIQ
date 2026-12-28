def test_cross_tenant_object_access_blocked(api_client, other_business_admin, seeded_data):
    api_client.force_authenticate(user=other_business_admin)
    prod = seeded_data["products"][0]
    res = api_client.get(f"/api/v1/products/{prod.id}/")
    assert res.status_code == 404
