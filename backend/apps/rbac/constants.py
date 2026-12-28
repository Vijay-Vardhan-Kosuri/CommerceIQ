"""System RBAC definitions: 8 standard roles and granular permissions."""

from django.db import transaction

from .models import Permission, Role, RolePermission

PERMISSIONS_CATALOG: list[tuple[str, str, str, str]] = [
    # Dashboard
    ("dashboard:view", "View Executive Dashboard", "dashboard", "Access executive KPIs and charts"),
    ("dashboard:export", "Export Dashboard Reports", "dashboard", "Download executive dashboard data"),
    # Sales
    ("sales:view", "View Sales Analytics", "sales", "View sales and revenue reports"),
    ("sales:export", "Export Sales Reports", "sales", "Export sales datasets and reports"),
    # Products
    ("products:view", "View Product Analytics", "products", "View products and performance analytics"),
    ("products:manage", "Manage Products", "products", "Create, update, and delete products"),
    # Customers & Segmentation
    ("customers:view", "View Customer Analytics", "customers", "View customer profiles and cohorts"),
    ("customers:manage", "Manage Customers", "customers", "Create, update, and delete customers"),
    ("customers:export", "Export Customer Data", "customers", "Export customer and segment data"),
    ("segmentation:view", "View Customer Segments", "segmentation", "View RFM segments and distributions"),
    ("segmentation:run", "Run RFM Segmentation", "segmentation", "Configure and execute RFM segmentation"),
    # Orders
    ("orders:view", "View Orders", "orders", "View order history, payments, refunds, returns"),
    ("orders:manage", "Manage Orders", "orders", "Create and update orders"),
    # Inventory
    ("inventory:view", "View Inventory Analytics", "inventory", "View stock levels and movements"),
    ("inventory:manage", "Manage Inventory", "inventory", "Adjust stock and manage reorder settings"),
    # Forecasting & ML
    ("forecasting:view", "View Demand Forecasts", "forecasting", "View demand forecasts and model metrics"),
    ("forecasting:run", "Train & Run Forecasts", "forecasting", "Train ML models and generate forecasts"),
    ("forecasting:manage", "Manage ML Models", "forecasting", "Register, promote, or delete ML models"),
    # Data Management
    (
        "datasets:view",
        "View Datasets & Imports",
        "data_management",
        "View uploaded datasets and import history",
    ),
    ("datasets:import", "Import Data Files", "data_management", "Upload CSV/XLSX files and execute imports"),
    ("datasets:manage", "Manage Datasets", "data_management", "Rollback imports or delete datasets"),
    # SQL Workspace
    ("sql:view", "View Saved SQL Queries", "sql_workspace", "View saved analytical SQL queries"),
    ("sql:execute", "Execute SQL Queries", "sql_workspace", "Run read-only analytical SELECT queries"),
    ("sql:export", "Export SQL Results", "sql_workspace", "Download SQL query results as CSV"),
    # Reports
    ("reports:view", "View Reports", "reports", "View generated and saved reports"),
    ("reports:create", "Create & Schedule Reports", "reports", "Create, publish, and schedule reports"),
    ("reports:export", "Export Reports", "reports", "Download PDF, CSV, and Excel reports"),
    # Notifications
    ("notifications:view", "View Notifications", "notifications", "View in-app alerts and notifications"),
    ("notifications:manage", "Manage Notifications", "notifications", "Mark read or delete notifications"),
    # Audit
    ("audit:view", "View Audit Logs", "audit", "Inspect security and administrative audit logs"),
    # Users, Roles & Settings
    ("users:view", "View Users", "users", "List and inspect user accounts"),
    ("users:manage", "Manage Users", "users", "Create, update, activate/deactivate users"),
    ("roles:view", "View Roles & Permissions", "rbac", "Inspect roles and permission assignments"),
    ("roles:manage", "Manage Roles & Permissions", "rbac", "Create roles and update permissions"),
    ("settings:view", "View System Settings", "settings", "View business and platform settings"),
    ("settings:manage", "Manage System Settings", "settings", "Update business and platform settings"),
]

ALL_CODES = [p[0] for p in PERMISSIONS_CATALOG]

ROLE_DEFINITIONS: list[dict] = [
    {
        "name": "Super Admin",
        "slug": "super-admin",
        "hierarchy_level": 100,
        "description": "Complete application access across all businesses, RBAC, ML models, and audit logs.",
        "permissions": ALL_CODES,
    },
    {
        "name": "Business Admin",
        "slug": "business-admin",
        "hierarchy_level": 90,
        "description": "Manage business operations, users within business scope, catalog, orders, and reports.",
        "permissions": [
            "dashboard:view",
            "dashboard:export",
            "sales:view",
            "sales:export",
            "products:view",
            "products:manage",
            "customers:view",
            "customers:manage",
            "customers:export",
            "segmentation:view",
            "segmentation:run",
            "orders:view",
            "orders:manage",
            "inventory:view",
            "inventory:manage",
            "forecasting:view",
            "forecasting:run",
            "datasets:view",
            "datasets:import",
            "datasets:manage",
            "sql:view",
            "sql:execute",
            "sql:export",
            "reports:view",
            "reports:create",
            "reports:export",
            "notifications:view",
            "notifications:manage",
            "audit:view",
            "users:view",
            "users:manage",
            "roles:view",
            "settings:view",
            "settings:manage",
        ],
    },
    {
        "name": "Analytics Manager",
        "slug": "analytics-manager",
        "hierarchy_level": 70,
        "description": "Manage analytical dashboards, custom metrics, datasets, forecasting reviews, and report publishing.",
        "permissions": [
            "dashboard:view",
            "dashboard:export",
            "sales:view",
            "sales:export",
            "products:view",
            "customers:view",
            "customers:export",
            "segmentation:view",
            "segmentation:run",
            "orders:view",
            "inventory:view",
            "forecasting:view",
            "forecasting:run",
            "forecasting:manage",
            "datasets:view",
            "datasets:import",
            "sql:view",
            "sql:execute",
            "sql:export",
            "reports:view",
            "reports:create",
            "reports:export",
            "notifications:view",
            "notifications:manage",
        ],
    },
    {
        "name": "Data Analyst",
        "slug": "data-analyst",
        "hierarchy_level": 60,
        "description": "Analyze sales and customer data, write custom SQL queries, run RFM segmentation and forecasting.",
        "permissions": [
            "dashboard:view",
            "dashboard:export",
            "sales:view",
            "sales:export",
            "products:view",
            "customers:view",
            "customers:export",
            "segmentation:view",
            "segmentation:run",
            "orders:view",
            "inventory:view",
            "forecasting:view",
            "forecasting:run",
            "datasets:view",
            "datasets:import",
            "sql:view",
            "sql:execute",
            "sql:export",
            "reports:view",
            "reports:create",
            "reports:export",
            "notifications:view",
            "notifications:manage",
        ],
    },
    {
        "name": "Inventory Manager",
        "slug": "inventory-manager",
        "hierarchy_level": 50,
        "description": "Manage inventory records, monitor stock levels, review inventory forecasts and reports.",
        "permissions": [
            "dashboard:view",
            "products:view",
            "products:manage",
            "inventory:view",
            "inventory:manage",
            "forecasting:view",
            "reports:view",
            "reports:export",
            "notifications:view",
            "notifications:manage",
        ],
    },
    {
        "name": "Sales Manager",
        "slug": "sales-manager",
        "hierarchy_level": 50,
        "description": "Monitor sales performance, revenue, order trends, product performance, and sales exports.",
        "permissions": [
            "dashboard:view",
            "dashboard:export",
            "sales:view",
            "sales:export",
            "products:view",
            "orders:view",
            "orders:manage",
            "customers:view",
            "reports:view",
            "reports:export",
            "notifications:view",
            "notifications:manage",
        ],
    },
    {
        "name": "Marketing Manager",
        "slug": "marketing-manager",
        "hierarchy_level": 50,
        "description": "Analyze customer behavior, segments, CLV, campaign performance, and retention.",
        "permissions": [
            "dashboard:view",
            "customers:view",
            "customers:export",
            "segmentation:view",
            "segmentation:run",
            "sales:view",
            "reports:view",
            "reports:export",
            "notifications:view",
            "notifications:manage",
        ],
    },
    {
        "name": "Viewer",
        "slug": "viewer",
        "hierarchy_level": 10,
        "description": "Read-only access to authorized dashboards and reports.",
        "permissions": [
            "dashboard:view",
            "sales:view",
            "products:view",
            "customers:view",
            "segmentation:view",
            "inventory:view",
            "forecasting:view",
            "reports:view",
            "notifications:view",
        ],
    },
]


@transaction.atomic
def seed_rbac_defaults() -> dict[str, Role]:
    perm_map: dict[str, Permission] = {}
    for code, name, module, desc in PERMISSIONS_CATALOG:
        perm, _ = Permission.objects.update_or_create(
            code=code,
            defaults={"name": name, "module": module, "description": desc},
        )
        perm_map[code] = perm

    roles_map: dict[str, Role] = {}
    for role_def in ROLE_DEFINITIONS:
        role, _ = Role.objects.update_or_create(
            slug=role_def["slug"],
            defaults={
                "name": role_def["name"],
                "description": role_def["description"],
                "hierarchy_level": role_def["hierarchy_level"],
                "is_system_role": True,
                "business": None,
            },
        )
        desired_perms = [perm_map[code] for code in role_def["permissions"] if code in perm_map]
        RolePermission.objects.filter(role=role).exclude(permission__in=desired_perms).delete()
        for perm in desired_perms:
            RolePermission.objects.get_or_create(role=role, permission=perm)
        roles_map[role.slug] = role

    return roles_map
