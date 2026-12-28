def test_sales_period_comparisons_and_margins(auth_client, seeded_data):
    res = auth_client.get("/api/v1/sales/overview/?granularity=daily")
    assert res.status_code == 200
    s = res.data["summary"]
    assert s["net_sales"] == 1800.0
    assert s["cogs"] == 700.0  # 10*50 + 10*20
    assert s["refunds"] == 10.0
    assert s["gross_profit"] == 1090.0
