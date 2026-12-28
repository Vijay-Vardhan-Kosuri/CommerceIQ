def test_sales_overview_and_export(auth_client, seeded_data):
    res = auth_client.get("/api/v1/sales/overview/?granularity=weekly")
    assert res.status_code == 200
    assert res.data["summary"]["order_count"] == 20
    assert res.data["summary"]["refunds"] == 10.0

    exp = auth_client.get("/api/v1/sales/export/")
    assert exp.status_code == 200
    assert "ORD-T-" in exp.content.decode()
