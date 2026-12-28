# Button & Interaction Audit

Every interactive control in the React frontend is bound to a real API action or validated form submission with loading states, error feedback, and confirmation dialogs for destructive actions.

| Module | Button | Required Permission | Click Action / Endpoint | Success & Failure Feedback |
|---|---|---|---|---|
| Auth | Sign In | Public | `POST /api/v1/auth/login/` | Redirects to `/` or displays 401/423 error banner |
| Auth | Sign Out | Authenticated | `POST /api/v1/auth/logout/` | Blacklists refresh token & redirects to `/login` |
| Dashboard | Refresh | `dashboard:view` | `GET /api/v1/dashboard/summary/` | Updates KPIs & charts; shows spinner |
| Dashboard | Export CSV | `dashboard:export` | `GET /api/v1/dashboard/export/` | Downloads `executive_dashboard.csv` |
| Sales | Export CSV | `sales:export` | `GET /api/v1/sales/export/` | Downloads `sales_report.csv` |
| Products | Compare | `products:view` | `GET /api/v1/products/compare/?ids=...` | Renders side-by-side comparison cards |
| Customers | Export CSV | `customers:export` | `GET /api/v1/customers/export/` | Downloads `customers_export.csv` |
| Segmentation | Run Segmentation | `segmentation:run` | `POST /api/v1/segments/run/` | Recomputes RFM & displays customer count banner |
| Forecasting | Train & Forecast | `forecasting:run` | `POST /api/v1/forecasting/train/` | Displays MAE/RMSE/MAPE & forecast chart or validation error |
| Inventory | Restock / Save | `inventory:manage` | `POST /api/v1/inventory/{id}/adjust/` | Updates stock & records `InventoryMovement` |
| SQL Workspace | Execute Query | `sql:execute` | `POST /api/v1/sql-workspace/execute/` | Renders result table & timing or SQL rejection error |
| SQL Workspace | Save Query | `sql:execute` | `POST /api/v1/sql-workspace/saved/` | Adds query to Saved Queries sidebar |
| SQL Workspace | Export CSV | `sql:export` | `POST /api/v1/sql-workspace/export/` | Downloads `sql_results.csv` |
| Data Mgmt | Preview / Import | `datasets:import` | `POST /api/v1/imports/upload/` | Shows preview table or creates `DataImportJob` |
| Data Mgmt | Rollback | `datasets:manage` | `POST /api/v1/imports/{id}/rollback/` | Confirmation dialog -> deletes imported rows |
| Reports | Create Report | `reports:create` | `POST /api/v1/reports/` | Generates report snapshot |
| Reports | CSV / Excel / PDF | `reports:export` | `GET /api/v1/reports/{id}/export/` | Downloads binary report file |
| Reports | Schedule / Delete | `reports:create` | `POST .../schedule/` or `DELETE` | Modal / confirmation dialog |
| Notifications | Mark Read / All | `notifications:manage` | `POST .../mark_read/` or `mark_all_read/` | Updates read state |
| Users | Add User / Toggle | `users:manage` | `POST /api/v1/users/`, `activate`/`deactivate` | Creates user or toggles active status |
| Settings | Save Settings | `settings:manage` | `PATCH /api/v1/settings/` | Persists business settings & shows confirmation |
