def test_reports_create_schedule_and_exports(auth_client, seeded_data):
    create = auth_client.post("/api/v1/reports/", {"name": "Q1 Sales", "report_type": "sales"}, format="json")
    assert create.status_code == 201
    rid = create.data["id"]

    assert auth_client.get(f"/api/v1/reports/{rid}/export/?export_format=csv").status_code == 200
    assert auth_client.get(f"/api/v1/reports/{rid}/export/?export_format=xlsx").status_code == 200
    assert auth_client.get(f"/api/v1/reports/{rid}/export/?export_format=pdf").status_code == 200

    sched = auth_client.post(f"/api/v1/reports/{rid}/schedule/", {"frequency": "weekly"}, format="json")
    assert sched.status_code == 201
