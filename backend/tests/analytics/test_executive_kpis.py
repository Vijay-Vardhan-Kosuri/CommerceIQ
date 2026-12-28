def test_executive_kpis_match_orders(auth_client, seeded_data):
    res = auth_client.get("/api/v1/dashboard/summary/")
    assert res.status_code == 200
    k = res.data["kpis"]
    # 10 orders * 120 + 10 orders * 60 = 1800
    assert k["total_revenue"] == 1800.0
    assert k["total_orders"] == 20
    assert k["average_order_value"] == 90.0
    assert k["total_units_sold"] == 20
