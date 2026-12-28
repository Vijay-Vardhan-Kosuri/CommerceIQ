def test_end_to_end_analytics_flow(auth_client, seeded_data):
    assert auth_client.get("/api/v1/dashboard/summary/").status_code == 200
    assert auth_client.post("/api/v1/segments/run/", {}, format="json").status_code == 200
    assert (
        auth_client.post(
            "/api/v1/forecasting/train/",
            {"algorithm": "linear_regression", "horizon_days": 7},
            format="json",
        ).status_code
        == 201
    )
