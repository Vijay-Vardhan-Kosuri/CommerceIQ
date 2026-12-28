def test_customers_crud_and_export(auth_client, seeded_data):
    res = auth_client.get("/api/v1/customers/")
    assert res.status_code == 200
    assert len(res.data["results"]) == 2

    exp = auth_client.get("/api/v1/customers/export/")
    assert exp.status_code == 200
    assert "alice@cust.local" in exp.content.decode()
