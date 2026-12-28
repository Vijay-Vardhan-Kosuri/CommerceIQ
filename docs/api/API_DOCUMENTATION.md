# API Documentation

Interactive OpenAPI 3.0 documentation is served at `/api/docs/` (Swagger UI) and `/api/redoc/` (ReDoc).

## Endpoint Groups (`/api/v1/`)
- **Auth**: `POST /auth/register/`, `POST /auth/login/`, `POST /auth/logout/`, `POST /auth/token/refresh/`, `POST /auth/verify-email/`, `POST /auth/password-reset/request/`, `POST /auth/password-reset/confirm/`, `GET|PATCH /auth/me/`, `GET /auth/login-history/`
- **Users & RBAC**: `CRUD /users/` (`POST /users/{id}/activate/`, `POST /users/{id}/deactivate/`), `CRUD /roles/`, `GET /permissions/`
- **Dashboard & Sales**: `GET /dashboard/summary/`, `GET /dashboard/export/`, `GET /sales/overview/`, `GET /sales/export/`
- **Products & Orders**: `CRUD /products/`, `GET /products/analytics/`, `GET /products/compare/?ids=1,2`, `CRUD /products/categories/`, `CRUD /products/brands/`, `CRUD /products/suppliers/`, `CRUD /orders/`
- **Customers & Segmentation**: `CRUD /customers/`, `GET /customers/analytics/`, `GET /customers/export/`, `GET /segments/summary/`, `POST /segments/run/`, `GET /segments/export/`
- **Forecasting**: `POST /forecasting/train/`, `GET /forecasting/runs/`, `GET /forecasting/models/`, `GET /forecasting/compare/`
- **Inventory**: `CRUD /inventory/`, `POST /inventory/{id}/adjust/`, `GET /inventory/analytics/`
- **Data Management**: `POST /imports/upload/`, `GET /imports/`, `POST /imports/{id}/rollback/`, `GET /datasets/`
- **SQL Workspace**: `POST /sql-workspace/execute/`, `POST /sql-workspace/export/`, `GET /sql-workspace/history/`, `GET /sql-workspace/schema/`, `CRUD /sql-workspace/saved/`
- **Reports, Notifications & Audit**: `CRUD /reports/`, `POST /reports/{id}/schedule/`, `GET /reports/{id}/export/?export_format=pdf|csv|xlsx`, `CRUD /notifications/`, `POST /notifications/{id}/mark_read/`, `POST /notifications/mark_all_read/`, `GET /audit-logs/`, `GET|PATCH /settings/`
