# flow-cert — Claude Code Context

## Project Overview

**flow-cert** is a UAE Food Safety Compliance Manager — a web app for managing certifications, training, and health & safety records for food & beverage workers in the UAE.

**Owner goals:**
1. ~~Remove all traces of Devin AI from the codebase and git history/config~~ — done
2. Tidy and restructure the repo properly
3. Build a sensible, demo-ready MVP for prospective clients

---

## Tech Stack

### Backend
- **Python 3.12** with **FastAPI**
- **Poetry** for dependency management (`backend/pyproject.toml`)
- **In-memory database** (plain Python lists) — proof of concept only, data resets on restart
- `psycopg` (PostgreSQL driver) is listed as a dep but is **not wired up** — DB migration is a planned step
- Deployed to **Fly.io** (`https://app-mepqnbmk.fly.dev`)

### Frontend
- **React 18 + TypeScript** with **Vite**
- **Tailwind CSS** + **shadcn/ui** (Radix UI primitives)
- `npm` for package management
- Dev server: `http://localhost:5173`
- Backend URL configured via `VITE_API_URL` in `frontend/.env`

---

## Repository Structure

```
flow-cert/
├── CLAUDE.md
├── README.md
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py          # All API logic — single file, all CRUD + dashboard stats
│   ├── pyproject.toml
│   ├── poetry.lock
│   └── tests/               # Empty — no tests written yet
└── frontend/
    ├── .env                 # VITE_API_URL=https://app-mepqnbmk.fly.dev
    ├── src/
    │   ├── App.tsx          # Entire UI in one monolithic component
    │   ├── main.tsx
    │   ├── App.css
    │   ├── components/ui/   # ~40 shadcn/ui components (mostly unused)
    │   └── hooks/
    │       └── use-mobile.tsx
    └── package.json
```

---

## Data Models

Five core entities, all stored in in-memory Python lists:

| Entity | Key Fields |
|---|---|
| `Worker` | name, email, phone, position, hire_date, status |
| `Certification` | worker_id, type, issue_date, expiry_date, issuing_authority, certificate_number, status |
| `Training` | worker_id, title, description, scheduled_date, completion_date, duration_hours, trainer_name, status |
| `HealthSafety` | worker_id, inspection_date, type, findings, corrective_actions, follow_up_date, status |
| `ComplianceRecord` | worker_id, record_date, regulation, status, notes |

### Enum values
- **CertificationType**: `food_handler`, `allergen_awareness`, `haccp`, `fire_safety`, `first_aid`, `health_screening`
- **CertificationStatus**: `active`, `expired`, `expiring_soon`
- **TrainingStatus**: `scheduled`, `completed`, `cancelled`
- **ComplianceStatus**: `compliant`, `non_compliant`, `pending`

---

## API Endpoints

All standard REST CRUD on:
- `/workers`
- `/certifications` (filterable by `?worker_id=`)
- `/trainings` (filterable by `?worker_id=`)
- `/health-safety` (filterable by `?worker_id=`)
- `/compliance` (filterable by `?worker_id=`)
- `GET /dashboard/stats` — aggregate counts
- `GET /healthz` — health check

CORS is fully open (`allow_origins=["*"]`).

---

## Current State & Known Gaps

- **No edit/delete UI** — backend supports it, frontend only has create + list
- **No routing** — everything is tabs in a single `App.tsx`
- **No persistent storage** — in-memory only
- **No authentication**
- **No tests** — `backend/tests/` is empty, no frontend tests
- **Monolithic frontend** — all logic in `App.tsx`, no page/feature separation
- **Unused dependencies**: `recharts`, `react-hook-form`, `zod`, `react-day-picker`, `react-resizable-panels`, and many others installed but not used
- **Unused shadcn/ui components**: ~40 components scaffolded, very few actually used

---

## MVP Goals (for client demos)

The MVP should demonstrate:
1. **Dashboard** with meaningful stats and visual charts
2. **Worker profiles** with full CRUD (add, view, edit, delete)
3. **Certification tracking** — expiry alerts, status indicators
4. **Training management** — schedule, mark complete, track history
5. **Health & Safety records** — log inspections and corrective actions
6. **Persistent storage** — wire up PostgreSQL (psycopg already installed)
7. **Clean, professional UI** appropriate for a compliance/regulatory tool

---

## Architecture Plan

### Implementation order

| Step | Scope | Depends on |
|------|-------|------------|
| 1 | Backend restructure | — |
| 2 | PostgreSQL + Alembic | Step 1 |
| 3 | Frontend restructure + routing | — |
| 4 | Typed API client | Step 3 |
| 5 | Forms + validation | Step 3 |
| 6 | Full CRUD UI (edit + delete) | Steps 4 + 5 |
| 7 | Dashboard charts | Step 4 |
| 8 | UX polish | Steps 6 + 7 |
| 9 | Cleanup | Last |

Steps 1–2 and 3–5 can proceed in parallel.

---

### Step 1 — Backend restructure

Split `backend/app/main.py` into a proper package:

```
backend/app/
├── main.py              # App factory, CORS, router registration only
├── database.py          # DB connection + session factory
├── models/              # SQLAlchemy ORM models
│   ├── worker.py
│   ├── certification.py
│   ├── training.py
│   ├── health_safety.py
│   └── compliance.py
├── schemas/             # Pydantic request/response models
│   ├── worker.py
│   ├── certification.py
│   ├── training.py
│   ├── health_safety.py
│   └── compliance.py
├── routes/              # FastAPI routers, one per entity
│   ├── workers.py
│   ├── certifications.py
│   ├── trainings.py
│   ├── health_safety.py
│   ├── compliance.py
│   └── dashboard.py
└── dependencies.py      # DB session via FastAPI Depends
```

### Step 2 — PostgreSQL + Alembic

- Add **SQLAlchemy 2.0** and **Alembic** to `pyproject.toml`
- Wire up `psycopg` (already installed) as the async driver
- Replace in-memory lists with ORM models
- Add `DATABASE_URL` env var — local `.env` and Fly.io secret

### Step 3 — Frontend restructure + routing

Split `App.tsx` (680 lines) into a feature-based layout:

```
frontend/src/
├── main.tsx
├── App.tsx              # Router + layout shell only
├── lib/
│   ├── api.ts           # Typed API client (centralise all fetch calls)
│   └── utils.ts         # (already exists)
├── types/
│   └── index.ts         # Shared TypeScript interfaces
├── components/
│   └── ui/              # shadcn/ui (already exists)
├── features/
│   ├── dashboard/
│   │   └── DashboardPage.tsx
│   ├── workers/
│   │   ├── WorkersPage.tsx
│   │   ├── WorkerForm.tsx
│   │   └── WorkerTable.tsx
│   ├── certifications/
│   ├── trainings/
│   ├── health-safety/
│   └── compliance/
└── hooks/
    └── useApi.ts        # Shared fetch/loading/error pattern
```

Add **React Router v6** with routes:
`/` `/workers` `/certifications` `/trainings` `/health-safety` `/compliance`

Replace tab navigation with a persistent sidebar using real URLs.

### Step 4 — Typed API client

- Centralise all `fetch()` calls in `lib/api.ts`
- Typed request/response using interfaces from `types/index.ts`
- Single `API_URL` config point

### Step 5 — Forms + validation

- Wire up **react-hook-form** + **zod** (both installed, currently unused)
- Define Zod schemas mirroring backend models
- Apply to all create forms and new edit forms

### Step 6 — Full CRUD UI

- Edit modals or inline forms for all 5 entities (backend PUT already exists)
- Delete with confirmation dialogs (backend DELETE already exists)
- Add missing Health & Safety create form (currently table-only)

### Step 7 — Dashboard charts

Wire up **recharts** (installed, unused):
- Certification status breakdown — pie or bar chart
- Training completion rate — bar chart
- Compliance status by worker — bar chart

### Step 8 — UX polish

- Loading skeletons on all data fetches
- **sonner** toasts for success/error feedback (installed, unused)
- Empty states for tables with no data
- Expiry alert banners for certifications expiring within 30 days

### Step 9 — Cleanup

- Delete `frontend/src/App.css` (unused legacy CSS)
- Audit and prune unused shadcn/ui components (~40 scaffolded, ~6 used)
- Remove unused npm dependencies

---

## Running Locally

### Backend
```bash
cd backend
poetry install
poetry run fastapi dev app/main.py
# Runs on http://localhost:8000
```

### Frontend
```bash
cd frontend
npm install
# Set VITE_API_URL=http://localhost:8000 in .env for local dev
npm run dev
# Runs on http://localhost:5173
```
