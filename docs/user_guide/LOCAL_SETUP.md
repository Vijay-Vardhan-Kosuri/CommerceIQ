# Local Setup Guide (Windows PowerShell, macOS, Linux)

## Prerequisites
- Python 3.12+
- Node.js 20+
- Docker Desktop (for PostgreSQL 16 and Redis 7) or local PostgreSQL + Redis

## Windows PowerShell Commands
```powershell
# 1. Start infrastructure
docker compose up -d postgres redis

# 2. Configure environment
Copy-Item .env.example .env

# 3. Backend virtual environment & migrations
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements\dev.txt
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_data --days 120
.\.venv\Scripts\python.exe manage.py runserver 8000

# 4. Frontend (in a second terminal)
cd frontend
npm.cmd install
npm.cmd run dev
```

## Linux / macOS Commands
```bash
docker compose up -d postgres redis
cp .env.example .env
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements/dev.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo_data --days 120
python manage.py runserver 8000

# In a second terminal:
cd frontend
npm install
npm run dev
```

## Running Without Docker (SQLite Local Fallback)
If PostgreSQL is not running locally, omit or comment out `DATABASE_URL` in `.env` and Django will use `backend/db.sqlite3` automatically with `InMemory` cache and eager Celery tasks.
