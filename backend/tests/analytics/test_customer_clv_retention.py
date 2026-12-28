def test_customer_clv_and_retention(auth_client, seeded_data):
    res = auth_client.get("/api/v1/customers/analytics/")
    assert res.status_code == 200
    s = res.data["summary"]
    assert s["total_customers"] == 2
    assert s["returning_customers"] == 2
    assert s["retention_rate_pct"] == 100.0
    assert s["estimated_clv"] > 0
