from apps.sql_workspace.validator import validate_read_only_sql


def test_valid_select_query_allowed():
    sql = validate_read_only_sql("SELECT region, SUM(net_amount) FROM orders GROUP BY region")
    assert sql.endswith("LIMIT 500")
