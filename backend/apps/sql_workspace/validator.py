from __future__ import annotations

import re
import time

import sqlparse
from django.db import connections, transaction

ALLOWED_TABLES = {
    "products",
    "product_categories",
    "brands",
    "suppliers",
    "customers",
    "orders",
    "order_items",
    "payments",
    "refunds",
    "returns",
    "inventory",
    "inventory_movements",
    "customer_segments",
    "customer_segment_assignments",
    "forecasting_runs",
    "forecast_results",
}

BLOCKED_TABLES = {
    "users",
    "roles",
    "permissions",
    "user_roles",
    "role_permissions",
    "audit_logs",
    "login_history",
    "django_migrations",
    "django_session",
    "sqlite_master",
    "pg_catalog",
    "information_schema",
}

FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "GRANT",
    "REVOKE",
    "EXEC",
    "EXECUTE",
    "COPY",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "VACUUM",
    "REPLACE",
    "MERGE",
    "CALL",
    "DO",
}

MAX_ROWS = 500


class SQLValidationError(ValueError):
    pass


def validate_read_only_sql(raw_sql: str) -> str:
    cleaned = (raw_sql or "").strip()
    if not cleaned:
        raise SQLValidationError("SQL query cannot be empty.")

    statements = [s for s in sqlparse.parse(cleaned) if str(s).strip() and str(s).strip() != ";"]
    if len(statements) != 1:
        raise SQLValidationError("Only a single SQL SELECT statement is permitted.")

    stmt = statements[0]
    stmt_type = stmt.get_type()
    if stmt_type != "SELECT":
        raise SQLValidationError("Only SELECT queries are allowed in the SQL Workspace.")

    upper_sql = cleaned.upper()
    for kw in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{kw}\b", upper_sql):
            raise SQLValidationError(f"Forbidden SQL keyword detected: {kw}")

    lower_sql = cleaned.lower()
    for blocked in BLOCKED_TABLES:
        if re.search(rf"\b{blocked}\b", lower_sql):
            raise SQLValidationError(f"Access to restricted table '{blocked}' is prohibited.")

    if re.search(r"\b(password|email_verification_token|secret)\b", lower_sql):
        raise SQLValidationError("Access to sensitive columns is prohibited.")

    # Ensure referenced tables after FROM / JOIN are in ALLOWED_TABLES
    referenced = re.findall(r"\b(?:from|join)\s+([a-zA-Z_][a-zA-Z0-9_]*)", lower_sql)
    for tbl in referenced:
        if tbl not in ALLOWED_TABLES:
            raise SQLValidationError(
                f"Table '{tbl}' is not in the authorized analytical schema: {sorted(ALLOWED_TABLES)}"
            )

    sql_no_semi = cleaned.rstrip().rstrip(";")
    if not re.search(r"\blimit\s+\d+\b", lower_sql):
        sql_no_semi = f"{sql_no_semi} LIMIT {MAX_ROWS}"

    return sql_no_semi


def execute_analytical_query(raw_sql: str, business_id: int) -> dict:
    safe_sql = validate_read_only_sql(raw_sql)
    conn = connections["sql_workspace_ro"]
    # In tests (SQLite :memory: or PostgreSQL TEST.MIRROR="default"),
    # route through the default test connection so uncommitted fixture rows are visible.
    if (conn.vendor == "sqlite" and "memory" in str(conn.settings_dict.get("NAME", ""))) or (
        conn.settings_dict.get("TEST", {}).get("MIRROR") == "default"
    ):
        conn = connections["default"]
    start = time.perf_counter()

    with transaction.atomic(using=conn.alias):
        with conn.cursor() as cursor:
            if conn.vendor == "postgresql":
                cursor.execute("SET LOCAL statement_timeout = 5000;")
            cursor.execute(safe_sql)
            columns = [col[0] for col in (cursor.description or [])]
            rows = cursor.fetchmany(MAX_ROWS)

    elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
    formatted_rows = [
        {
            col: (val.isoformat() if hasattr(val, "isoformat") else val)
            for col, val in zip(columns, row, strict=False)
        }
        for row in rows
    ]
    return {
        "columns": columns,
        "rows": formatted_rows,
        "row_count": len(formatted_rows),
        "execution_time_ms": elapsed_ms,
        "executed_sql": safe_sql,
    }
