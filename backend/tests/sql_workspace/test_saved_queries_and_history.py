def test_saved_queries_and_execution_history(auth_client, seeded_data):
    save = auth_client.post(
        "/api/v1/sql-workspace/saved/",
        {"name": "All Orders", "sql_text": "SELECT id, order_number FROM orders"},
        format="json",
    )
    assert save.status_code == 201

    auth_client.post("/api/v1/sql-workspace/execute/", {"sql_text": "SELECT id FROM orders"}, format="json")
    hist = auth_client.get("/api/v1/sql-workspace/history/")
    assert hist.status_code == 200
    assert len(hist.data) >= 1
