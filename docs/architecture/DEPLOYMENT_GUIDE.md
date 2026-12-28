# Deployment Guide

## Docker Compose Production Deployment
1. Copy `.env.example` to `.env` and set strong `DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`, `SQL_WORKSPACE_DB_PASSWORD`, and `DJANGO_SETTINGS_MODULE=config.settings.production`.
2. Build and start all services:
```bash
docker compose up -d --build
```
3. Run migrations and seed initial RBAC roles:
```bash
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_demo_data
```
