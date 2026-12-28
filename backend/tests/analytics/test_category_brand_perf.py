def test_category_and_brand_breakdown(auth_client, seeded_data):
    res = auth_client.get("/api/v1/products/analytics/")
    assert res.status_code == 200
    assert len(res.data["category_performance"]) == 1
    assert res.data["category_performance"][0]["category"] == "Electronics"
    assert len(res.data["brand_performance"]) == 1
    assert res.data["brand_performance"][0]["brand"] == "ApexTech"
