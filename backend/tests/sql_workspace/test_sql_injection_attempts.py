import pytest

from apps.sql_workspace.validator import SQLValidationError, validate_read_only_sql


@pytest.mark.parametrize(
    "stacked_sql",
    [
        "SELECT * FROM orders; DROP TABLE orders;",
        "SELECT * FROM products; DELETE FROM users;",
        "",
    ],
)
def test_sql_injection_and_stacked_queries_blocked(stacked_sql):
    with pytest.raises(SQLValidationError):
        validate_read_only_sql(stacked_sql)
