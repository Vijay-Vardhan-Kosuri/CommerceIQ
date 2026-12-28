def test_orders_listing_and_filtering(auth_client, seeded_data):
    res = auth_client.get("/api/v1/orders/?region=Europe")
    assert res.status_code == 200
    assert all(o["region"] == "Europe" for o in res.data["results"])
