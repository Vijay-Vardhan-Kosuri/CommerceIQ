def test_health_and_schema_endpoints(api_client):
    assert api_client.get("/api/health/").status_code == 200
    assert api_client.get("/api/schema/").status_code == 200
    assert api_client.get("/api/docs/").status_code == 200
