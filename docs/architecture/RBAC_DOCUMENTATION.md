# RBAC Documentation

## Role Hierarchy
1. **Super Admin (`super-admin`, Level 100)**: Full platform access, system roles, audit logs, ML models, multi-business access.
2. **Business Admin (`business-admin`, Level 90)**: Full business-scoped operations, user management, catalog, orders, reports, settings.
3. **Analytics Manager (`analytics-manager`, Level 70)**: Dashboards, forecasting management, segmentation, SQL workspace, reports.
4. **Data Analyst (`data-analyst`, Level 60)**: SQL workspace, RFM segmentation, forecasting execution, exports.
5. **Inventory Manager (`inventory-manager`, Level 50)**: Inventory adjustments, stock analytics, product management.
6. **Sales Manager (`sales-manager`, Level 50)**: Sales overview, orders, revenue exports.
7. **Marketing Manager (`marketing-manager`, Level 50)**: Customer analytics, RFM segmentation, CLV/cohort analysis.
8. **Viewer (`viewer`, Level 10)**: Read-only access to authorized dashboards and reports.

## Safeguards
- Enforced server-side on every DRF ViewSet/APIView via `HasPermission("resource:action")`.
- Non-Super-Admin users cannot assign `super-admin` or modify roles at/above their own `hierarchy_level`.
- All user/role/permission changes are recorded in `audit_logs`.
