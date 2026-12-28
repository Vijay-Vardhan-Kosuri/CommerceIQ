def test_inventory_manager_permissions(api_client, inventory_manager, seeded_data):
    api_client.force_authenticate(user=inventory_manager)
    assert api_client.get("/api/v1/inventory/analytics/").status_code == 200
    inv = seeded_data["inventories"][0]
    assert (
        api_client.post(
            f"/api/v1/inventory/{inv.id}/adjust/", {"quantity_delta": 5}, format="json"
        ).status_code
        == 200
    )
    assert (
        api_client.post(
            "/api/v1/sql-workspace/execute/", {"sql_text": "SELECT id FROM products"}, format="json"
        ).status_code
        == 403
    )
