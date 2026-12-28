def test_analytics_manager_permissions(api_client, analytics_manager, seeded_data):
    api_client.force_authenticate(user=analytics_manager)
    assert api_client.get("/api/v1/dashboard/summary/").status_code == 200
    assert api_client.get("/api/v1/forecasting/runs/").status_code == 200
    assert api_client.post("/api/v1/segments/run/", {}, format="json").status_code == 200
    assert api_client.get("/api/v1/users/").status_code == 403
