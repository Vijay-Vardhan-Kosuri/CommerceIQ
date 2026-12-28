def test_product_ranking_order(auth_client, seeded_data):
    res = auth_client.get("/api/v1/products/analytics/")
    assert res.status_code == 200
    prods = res.data["products"]
    assert prods[0]["sku"] == "TST-001"
    assert prods[0]["rank"] == 1
    assert prods[0]["revenue"] == 1200.0
