def test_invalid_inputs_rejected_with_400(auth_client):
    res = auth_client.post(
        "/api/v1/products/",
        {"sku": "", "name": "", "unit_cost": "not_a_number", "unit_price": "10.00"},
        format="json",
    )
    assert res.status_code == 400
