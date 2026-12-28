def test_revenue_growth_date_filtering(auth_client, seeded_data):
    res = auth_client.get("/api/v1/dashboard/summary/?granularity=weekly")
    assert res.status_code == 200
    assert len(res.data["revenue_trend"]) >= 1
    assert res.data["filters"]["granularity"] == "weekly"
