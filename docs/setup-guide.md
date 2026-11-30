# LexiBridge — Development Setup Guide

This guide describes the target local development environment for LexiBridge.

---

## 1. Prerequisites

- **Python**: 3.12+ (`python3 --version`)
- **Node.js**: 20+ LTS (`node --version`) and `npm` 10+
- **PostgreSQL**: 15+ (local installation or Docker container)
- **Git**: 2.40+

---

## 2. Repository Layout

```text
lexibridge/
├── frontend/   # Next.js (App Router, TypeScript, Tailwind CSS)
├── backend/    # Django + Django REST Framework
└── docs/       # Architecture, schema, API, security, QA & deployment docs
```

---

## 3. Backend Setup (Implemented in Phase 1)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/development.txt

cp .env.example .env
# Edit .env with local PostgreSQL credentials and a development SECRET_KEY

python manage.py migrate
python manage.py runserver
```

- API base URL: `http://localhost:8000/api/v1/`
- Health check: `GET http://localhost:8000/api/v1/health/`
- OpenAPI docs (Swagger UI): `http://localhost:8000/api/v1/docs/`

---

## 4. Frontend Setup (Implemented in Phase 1)

```bash
cd frontend
npm install

cp .env.example .env.local
# Ensure NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

npm run dev
```

- Frontend URL: `http://localhost:3000`

---

## 5. Environment Variables Policy

- Never commit `.env` or `.env.local` files to Git.
- Only `.env.example` templates with placeholder values are committed.
- Never place backend secrets or third-party API keys in `NEXT_PUBLIC_*` variables.
