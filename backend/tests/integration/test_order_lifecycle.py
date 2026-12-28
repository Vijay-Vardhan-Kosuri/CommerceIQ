def test_order_lifecycle_flow(auth_client, seeded_data):
    cust = seeded_data["customers"][0]
    res = auth_client.post(
        "/api/v1/orders/",
        {
            "order_number": "ORD-LIFE-1",
            "customer": cust.id,
            "status": "processing",
            "order_date": "2026-12-20T10:00:00Z",
            "region": "North America",
            "channel": "web",
            "gross_amount": "150.00",
            "discount_amount": "10.00",
            "tax_amount": "12.00",
            "net_amount": "140.00",
        },
        format="json",
    )
    assert res.status_code == 201
    oid = res.data["id"]
    upd = auth_client.patch(f"/api/v1/orders/{oid}/", {"status": "shipped"}, format="json")
    assert upd.status_code == 200
    assert upd.data["status"] == "shipped"
