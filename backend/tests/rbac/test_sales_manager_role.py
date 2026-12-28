def test_sales_manager_permissions(api_client, sales_manager, seeded_data):
    api_client.force_authenticate(user=sales_manager)
    assert api_client.get("/api/v1/sales/overview/").status_code == 200
    assert api_client.get("/api/v1/orders/").status_code == 200
    assert api_client.post("/api/v1/segments/run/", {}, format="json").status_code == 403
