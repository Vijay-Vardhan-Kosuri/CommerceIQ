def test_tenant_isolation_flow_across_endpoints(api_client, other_business_admin, seeded_data):
    api_client.force_authenticate(user=other_business_admin)
    assert len(api_client.get("/api/v1/products/").data["results"]) == 0
    assert len(api_client.get("/api/v1/customers/").data["results"]) == 0
    assert len(api_client.get("/api/v1/orders/").data["results"]) == 0
