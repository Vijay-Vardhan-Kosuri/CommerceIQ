import pytest

from apps.sql_workspace.validator import SQLValidationError, validate_read_only_sql


@pytest.mark.parametrize(
    "bad_sql",
    [
        "DELETE FROM orders",
        "DROP TABLE products",
        "UPDATE customers SET email = 'x@y.com'",
        "INSERT INTO products (sku, name) VALUES ('A', 'B')",
        "ALTER TABLE orders ADD COLUMN x INT",
        "TRUNCATE TABLE orders",
    ],
)
def test_destructive_sql_blocked(bad_sql):
    with pytest.raises(SQLValidationError):
        validate_read_only_sql(bad_sql)
