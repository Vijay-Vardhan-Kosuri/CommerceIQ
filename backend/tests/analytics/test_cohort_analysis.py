def test_cohort_analysis_buckets(auth_client, seeded_data):
    res = auth_client.get("/api/v1/customers/analytics/")
    assert res.status_code == 200
    assert len(res.data["cohorts"]) >= 1
    assert res.data["cohorts"][0]["acquired"] >= 1
