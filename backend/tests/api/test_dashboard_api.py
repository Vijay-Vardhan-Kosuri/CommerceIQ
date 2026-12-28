def test_dashboard_summary_and_export(auth_client, seeded_data):
    res = auth_client.get("/api/v1/dashboard/summary/")
    assert res.status_code == 200
    assert res.data["kpis"]["total_orders"] == 20
    assert res.data["kpis"]["total_revenue"] > 0

    exp = auth_client.get("/api/v1/dashboard/export/")
    assert exp.status_code == 200
    assert exp["Content-Type"] == "text/csv"
