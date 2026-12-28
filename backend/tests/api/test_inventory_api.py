def test_inventory_analytics_and_adjustment(auth_client, seeded_data):
    res = auth_client.get("/api/v1/inventory/analytics/")
    assert res.status_code == 200
    assert res.data["summary"]["low_stock_count"] == 1

    inv = seeded_data["inventories"][1]
    adj = auth_client.post(
        f"/api/v1/inventory/{inv.id}/adjust/",
        {"quantity_delta": 30, "movement_type": "restock"},
        format="json",
    )
    assert adj.status_code == 200
    assert adj.data["quantity_on_hand"] == 38
