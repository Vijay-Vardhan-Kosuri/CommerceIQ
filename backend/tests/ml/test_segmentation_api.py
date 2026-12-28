def test_segmentation_api_run_and_summary(auth_client, seeded_data):
    run = auth_client.post("/api/v1/segments/run/", {}, format="json")
    assert run.status_code == 200
    assert run.data["customers_segmented"] == 2

    summary = auth_client.get("/api/v1/segments/summary/")
    assert summary.status_code == 200
    assert summary.data["total_segmented"] == 2
