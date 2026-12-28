# E-Commerce Analytics & Intelligence Platform (CommerceIQ)

A full-stack, multi-tenant e-commerce business intelligence, RFM customer segmentation, machine learning demand forecasting, inventory optimization, and read-only SQL analytics platform.

## Tech Stack
- **Backend**: Python 3.12, Django 5.1, Django REST Framework, SimpleJWT, Celery, Redis, Pandas, NumPy, Scikit-learn, Statsmodels, ReportLab, OpenPyXL
- **Database**: PostgreSQL 16 (with dedicated `ecom_readonly` role for SQL Workspace)
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, React Router, Recharts, React Hook Form, Zod
- **Testing & CI**: Pytest, Django Test Framework, Vitest, React Testing Library, Playwright, Ruff, ESLint, GitHub Actions

## Quick Start (Local Host)

### 1. Start PostgreSQL & Redis via Docker Compose
```powershell
docker compose up -d postgres redis
```

### 2. Backend Setup (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements\dev.txt
Copy-Item ..\.env.example ..\.env
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_data --days 120
.\.venv\Scripts\python.exe manage.py runserver 8000
```

### 3. Celery Worker (Optional / Async Tasks)
```powershell
cd backend
.\.venv\Scripts\celery.exe -A config worker -l info --pool=solo
```

### 4. Frontend Setup (Windows PowerShell)
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

### 5. Local URLs
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/api/docs/
- **Django Admin**: http://localhost:8000/admin/

### Demo Credentials
- **Super Admin**: `superadmin@ecom.local` / `DemoPass123!`
- **Business Admin**: `admin@ecom.local` / `DemoPass123!`
- **Data Analyst**: `analyst@ecom.local` / `DemoPass123!`
- **Inventory Manager**: `inventory@ecom.local` / `DemoPass123!`
- **Sales Manager**: `sales@ecom.local` / `DemoPass123!`
- **Marketing Manager**: `marketing@ecom.local` / `DemoPass123!`
- **Viewer**: `viewer@ecom.local` / `DemoPass123!`

## Documentation Index
- [System Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Database Schema](docs/database/DATABASE_SCHEMA.md)
- [Local Setup Guide](docs/user_guide/LOCAL_SETUP.md)
- [API Documentation](docs/api/API_DOCUMENTATION.md)
- [RBAC Matrix](docs/architecture/RBAC_DOCUMENTATION.md)
- [ML Pipeline](docs/architecture/ML_PIPELINE.md)
- [Testing Guide](docs/acceptance_criteria/TESTING_GUIDE.md)
- [Button & Interaction Audit](docs/acceptance_criteria/BUTTON_INTERACTION_AUDIT.md)
- [Deployment Guide](docs/architecture/DEPLOYMENT_GUIDE.md)
- [Contributing](CONTRIBUTING.md)
