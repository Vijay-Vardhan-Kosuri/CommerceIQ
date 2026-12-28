# System Architecture

## 1. Architectural Overview

The **E-Commerce Analytics & Intelligence Platform** is designed as a modular, multi-tenant business intelligence and machine learning system using a monorepo structure:

- **Backend (`backend/`)**: Django 5.1 + Django REST Framework + SimpleJWT + drf-spectacular (OpenAPI 3.0). Business logic is organized into 16 domain apps under `backend/apps/`.
- **Asynchronous Processing**: Celery workers + Celery Beat backed by Redis for demand forecasting, RFM segmentation runs, bulk CSV/XLSX data imports, scheduled reports, and alert evaluation.
- **Database (`PostgreSQL 16`)**: Normalized relational schema with strict foreign keys, composite indexes, business-level tenant isolation (`business_id`), and a dedicated **read-only PostgreSQL role** (`ecom_readonly`) for the SQL Analytics Workspace.
- **ML Pipeline (`ml/`)**: Modular preprocessing, feature engineering, chronological train/test splitting, RFM segmentation, and forecasting models (Linear Regression, Random Forest, Gradient Boosting, ARIMA, Exponential Smoothing) with versioned artifact storage.
- **Frontend (`frontend/`)**: React 18 + TypeScript + Vite + Tailwind CSS + TanStack Query + React Router + Recharts + React Hook Form + Zod.

## 2. High-Level Component Diagram

```mermaid
flowchart LR
    U["Browser / Analyst UI"] --> FE["React + Vite Frontend (:5173)"]
    FE -->|"REST / JWT / JSON"| API["Django REST API (:8000)"]
    API -->|"ORM / Transactions"| PG[("PostgreSQL 16")]
    API -->|"Read-Only Connection"| PGRO[("PostgreSQL Read-Only Role")]
    API -->|"Cache & Rate Limits"| RD[("Redis 7")]
    API -->|"Task Dispatch"| RD
    RD --> CW["Celery Worker"]
    CB["Celery Beat"] --> RD
    CW --> ML["ML & Forecasting Engine"]
    CW --> PG
```

## 3. Security & Multi-Tenancy Boundaries

1. **Authentication**: JWT access/refresh tokens with rotation, blacklisting on logout, password hashing (PBKDF2/Argon2), login history, and failed-attempt tracking.
2. **RBAC**: 8 predefined roles (`Super Admin`, `Business Admin`, `Analytics Manager`, `Data Analyst`, `Inventory Manager`, `Sales Manager`, `Marketing Manager`, `Viewer`) with granular `resource:action` permissions enforced on every DRF viewset and mirrored in React navigation/guards.
3. **Business Isolation**: Every analytical and operational record is scoped to a `Business` tenant. Non-Super-Admin users can only query and mutate records belonging to their assigned business.
4. **SQL Workspace Isolation**: Queries execute through a separate read-only database connection, parsed and validated via `sqlparse` to permit only single `SELECT` statements on whitelisted analytical tables, with statement timeout and row-limit enforcement.
