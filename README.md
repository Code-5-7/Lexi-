# LexiBridge

An AI-powered bilingual (English & Kiswahili) reading and learning support platform for learners who experience reading difficulties.

> **Disclaimer**: LexiBridge is an educational support platform. It does not diagnose dyslexia or replace qualified specialists.

## Project Structure

```text
lexibridge/
├── frontend/   # Next.js (App Router, TypeScript, Tailwind CSS)
├── backend/    # Django + Django REST Framework + PostgreSQL
├── docs/       # Architecture, schema, API, security, and setup guides
├── .gitignore
└── README.md
```

## Quick Start

See [docs/setup-guide.md](docs/setup-guide.md) for full setup instructions.

### Start PostgreSQL (via Docker)
```bash
docker compose up -d postgres
```

### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/development.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```
