def test_marketing_manager_permissions(api_client, marketing_manager, seeded_data):
    api_client.force_authenticate(user=marketing_manager)
    assert api_client.get("/api/v1/customers/analytics/").status_code == 200
    assert api_client.get("/api/v1/segments/summary/").status_code == 200
    assert api_client.get("/api/v1/inventory/analytics/").status_code == 403
