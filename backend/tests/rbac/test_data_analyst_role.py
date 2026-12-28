def test_data_analyst_permissions(api_client, data_analyst, seeded_data):
    api_client.force_authenticate(user=data_analyst)
    assert (
        api_client.post(
            "/api/v1/sql-workspace/execute/", {"sql_text": "SELECT id, sku FROM products"}, format="json"
        ).status_code
        == 200
    )
    assert api_client.post("/api/v1/segments/run/", {}, format="json").status_code == 200
    assert api_client.get("/api/v1/audit-logs/").status_code == 403
    assert api_client.get("/api/v1/settings/").status_code == 403
