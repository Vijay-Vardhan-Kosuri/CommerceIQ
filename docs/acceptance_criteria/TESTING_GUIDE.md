# Testing Guide

## Test Suite Overview (120 Test Files)
- **Backend (96 files)**: `backend/tests/{unit,integration,api,auth,rbac,database,analytics,sql_workspace,ml,forecasting,data_ingestion,security,performance}/`
- **Frontend (24 files)**: `frontend/tests/{unit,integration,e2e}/`

## Running Locally
```powershell
# Backend tests with coverage
cd backend
.\.venv\Scripts\python.exe -m pytest --cov=apps --cov=../ml --cov-report=term-missing

# Backend lint
.\.venv\Scripts\ruff.exe check .

# Frontend unit & integration tests
cd ..\frontend
npm.cmd run test

# Frontend lint & typecheck
npm.cmd run lint
npm.cmd run build

# Playwright E2E (requires backend + frontend running)
npm.cmd run test:e2e
```
