def test_product_comparison_endpoint(auth_client, seeded_data):
    p1, p2 = seeded_data["products"]
    res = auth_client.get(f"/api/v1/products/compare/?ids={p1.id},{p2.id}")
    assert res.status_code == 200
    assert len(res.data["results"]) == 2
    assert res.data["results"][0]["gross_profit"] > 0
