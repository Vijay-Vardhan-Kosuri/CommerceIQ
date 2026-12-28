def test_forecasting_api_and_chronological_split(auth_client, seeded_data):
    res = auth_client.post(
        "/api/v1/forecasting/train/",
        {"algorithm": "linear_regression", "target_type": "daily_sales", "horizon_days": 7},
        format="json",
    )
    assert res.status_code == 201
    assert res.data["train_end"] < res.data["test_start"]
    assert len(res.data["results"]) == 7

    comp = auth_client.get("/api/v1/forecasting/compare/")
    assert comp.status_code == 200
    assert len(comp.data["models"]) >= 1
