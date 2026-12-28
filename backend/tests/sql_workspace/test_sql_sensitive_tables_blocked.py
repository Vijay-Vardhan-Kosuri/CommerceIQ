import pytest

from apps.sql_workspace.validator import SQLValidationError, validate_read_only_sql


@pytest.mark.parametrize(
    "restricted_sql",
    [
        "SELECT * FROM users",
        "SELECT * FROM audit_logs",
        "SELECT * FROM roles",
        "SELECT password FROM products",
    ],
)
def test_restricted_tables_and_columns_blocked(restricted_sql):
    with pytest.raises(SQLValidationError):
        validate_read_only_sql(restricted_sql)
