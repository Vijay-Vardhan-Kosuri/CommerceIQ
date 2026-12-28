def test_sql_execute_and_csv_export(auth_client, seeded_data):
    exec_res = auth_client.post(
        "/api/v1/sql-workspace/execute/",
        {"sql_text": "SELECT sku, name FROM products ORDER BY sku"},
        format="json",
    )
    assert exec_res.status_code == 200
    assert exec_res.data["row_count"] == 2

    exp_res = auth_client.post(
        "/api/v1/sql-workspace/export/",
        {"sql_text": "SELECT sku, name FROM products ORDER BY sku"},
        format="json",
    )
    assert exp_res.status_code == 200
    assert "TST-001" in exp_res.content.decode()
