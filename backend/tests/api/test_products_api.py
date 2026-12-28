def test_products_crud_and_analytics(auth_client, seeded_data):
    list_res = auth_client.get("/api/v1/products/")
    assert list_res.status_code == 200
    assert len(list_res.data["results"]) == 2

    create_res = auth_client.post(
        "/api/v1/products/",
        {"sku": "TST-003", "name": "Laptop Stand", "unit_cost": "15.00", "unit_price": "45.00"},
        format="json",
    )
    assert create_res.status_code == 201
    assert auth_client.get("/api/v1/products/analytics/").status_code == 200
