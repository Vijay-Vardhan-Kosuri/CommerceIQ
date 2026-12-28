def test_report_generation_and_reopen_flow(auth_client, seeded_data):
    create = auth_client.post(
        "/api/v1/reports/",
        {"name": "Integration Product Report", "report_type": "product"},
        format="json",
    )
    assert create.status_code == 201
    rid = create.data["id"]
    fetch = auth_client.get(f"/api/v1/reports/{rid}/")
    assert fetch.status_code == 200
    assert len(fetch.data["payload_json"]["rows"]) == 2
