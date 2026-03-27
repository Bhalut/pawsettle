# Pawsettle

A pet insurance reimbursement platform where pet owners submit medical invoices and support agents review them through a structured claim lifecycle.

Built as a modular Django monolith (backend) with a Vue 3 single-page application (frontend), orchestrated via Docker Compose.

---

## Quick Start

### Prerequisites

- Docker Desktop (or Docker Engine + Compose v2)
- No other dependencies required — everything runs inside containers.

### 1. Clone and start

```bash
git clone <repo-url> && cd pawsettle
docker compose up --build
```

Wait until you see `Watching for file changes with StatReloader` in the backend logs.

### 2. Initialize the database

```bash
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_demo
```

### 3. Open the app

| Service       | URL                                  |
|---------------|--------------------------------------|
| Frontend      | http://localhost:5173                 |
| API Health    | http://localhost:8000/api/health/     |
| Swagger UI    | http://localhost:8000/api/docs/       |
| OpenAPI Schema| http://localhost:8000/api/schema/     |

### Demo Accounts

| Role     | Email                           | Password      |
|----------|---------------------------------|---------------|
| Customer | customer.demo@pawsettle.test    | DemoPass123!  |
| Support  | support.demo@pawsettle.test     | DemoPass123!  |
| Admin    | admin.demo@pawsettle.test       | DemoPass123!  |

---

## What It Does

### For Pet Owners (Customer role)

1. **Register a pet** with name, species, birth date, and coverage start date. The system auto-calculates a 365-day coverage window.
2. **Submit a claim** by selecting a covered pet, entering the event/invoice dates and amount, and uploading the invoice file (PDF, JPG, or PNG).
3. **Track claim status** in real-time as it moves through the lifecycle.

### For Support Agents (Support role)

1. **Review claims** in a purpose-built queue with keyboard shortcuts (Arrow keys to navigate, A to approve, R to reject).
2. **Approve or reject** claims with review notes. Rejections require a written justification.
3. **View the original invoice** side-by-side with claim details.

### Claim Lifecycle

```
SUBMITTED → PROCESSING → IN_REVIEW → APPROVED
                │              └───→ REJECTED
                └──────────────────→ REJECTED (auto, if outside coverage)
```

1. A customer submits a claim → status becomes **PROCESSING**.
2. A Celery background task validates the invoice date against the pet's coverage window.
3. If valid → **IN_REVIEW**. If outside coverage → auto-**REJECTED**.
4. A support agent reviews and approves or rejects the claim.
5. The final status is visible to the customer in real-time.

---

## Tech Stack

| Layer      | Technology                                                  |
|------------|-------------------------------------------------------------|
| Backend    | Python 3.12, Django 5, Django REST Framework, django-fsm    |
| Frontend   | Vue 3, TypeScript, Vite, Pinia, Axios, Vitest               |
| Async      | Celery with Redis broker                                     |
| Database   | PostgreSQL 15                                                |
| Containers | Docker Compose (db, redis, backend, worker, frontend)        |

---

## Architecture

### Backend — Layered Service Pattern

Each Django app (`users`, `pets`, `claims`) follows this structure:

```
apps/<name>/
├── api/            Serializers, views, URL routing
├── application/    services.py (writes), selectors.py (reads)
├── domain/         policies.py (business rules), exceptions.py
├── infrastructure/ Celery tasks, file hashing
└── models.py       Django ORM + FSM transitions
```

**Key principle:** Business logic lives in the service layer, not in views or models. Views handle HTTP concerns and delegate to services, which enforce domain policies inside database transactions.

### Frontend — Feature Modules

```
src/
├── api/           Axios client with silent JWT refresh
├── modules/       Feature pages (auth, dashboard, claims, pets, support)
├── shared/ui/     Reusable components (Button, Card, Badge, etc.)
├── store/         Pinia auth store
└── router/        Vue Router with auth guards and role-based access
```

### Key Design Decisions

- **django-fsm** enforces the claim state machine at the model level. Invalid transitions raise `TransitionNotAllowed`, making the lifecycle impossible to break even from the Django shell.
- **SHA-256 invoice hashing** with a `UNIQUE` constraint prevents duplicate submissions at the database level (not just application logic).
- **`transaction.on_commit()`** dispatches Celery tasks only after the claim row is committed, preventing race conditions between the API response and the background worker.
- **`select_for_update()`** on claim processing prevents concurrent workers from processing the same claim.
- **Cookie-based JWT auth** with `HttpOnly` cookies — the frontend never touches tokens directly.

---

## API Endpoints

### Authentication
| Method | Endpoint              | Description             |
|--------|-----------------------|-------------------------|
| POST   | /api/auth/register/   | Create a new account    |
| POST   | /api/auth/login/      | Sign in (sets cookies)  |
| POST   | /api/auth/refresh/    | Refresh access token    |
| POST   | /api/auth/logout/     | Clear auth cookies      |
| GET    | /api/auth/me/         | Current user profile    |

### Pets (Owner CRUD)
| Method | Endpoint           | Description              |
|--------|--------------------|--------------------------|
| GET    | /api/pets/         | List own pets            |
| POST   | /api/pets/         | Register a new pet       |
| GET    | /api/pets/{id}/    | Retrieve a pet           |
| PUT    | /api/pets/{id}/    | Update a pet (owner only)|
| DELETE | /api/pets/{id}/    | Delete a pet (owner only, no claims)|

### Claims (Customer)
| Method | Endpoint           | Description              |
|--------|--------------------|--------------------------|
| GET    | /api/claims/       | List own claims          |
| POST   | /api/claims/       | Submit a new claim       |
| GET    | /api/claims/{id}/  | Retrieve a claim         |

### Support Review (Support/Admin)
| Method | Endpoint                          | Description             |
|--------|-----------------------------------|-------------------------|
| GET    | /api/support/claims/              | List all claims         |
| GET    | /api/support/claims/{id}/         | Retrieve a claim        |
| POST   | /api/support/claims/{id}/approve/ | Approve a claim         |
| POST   | /api/support/claims/{id}/reject/  | Reject a claim          |

All error responses follow a consistent envelope: `{ "code": "...", "message": "...", "details": {...} }`.

---

## Business Rules

- **Coverage window:** `coverage_end = coverage_start + 365 days`. Computed automatically on save.
- **Claim date validation:** The `date_of_event` must fall within the pet's coverage period. Claims outside coverage are auto-rejected during background processing.
- **Duplicate invoice prevention:** Each uploaded invoice is hashed with SHA-256. A `UNIQUE` database constraint prevents the same file from being submitted twice (returns 409 Conflict).
- **Ownership enforcement:** Customers can only see and modify their own pets and claims. Queryset scoping prevents IDOR attacks.
- **Role-based access:** Customers cannot access support endpoints. Support cannot create pets or submit claims.
- **Cascade protection:** Pets with existing claims cannot be deleted.
- **Rejection notes:** Support must provide written notes when rejecting a claim.

---

## Running Tests

### Backend (57 tests)

```bash
# Inside Docker
docker compose exec backend python manage.py test -v 1

# Or locally with SQLite fallback
cd backend
ALLOW_SQLITE_FALLBACK=1 uv run python manage.py test -v 1
```

### Frontend (30 tests)

```bash
cd frontend && pnpm test
```

### Linting

```bash
# Backend
cd backend && uv run ruff check . && uv run ruff format --check .

# Frontend
cd frontend && pnpm exec eslint . && pnpm exec vue-tsc --noEmit
```

---

## QA Walkthrough

A complete manual test flow to verify the system end-to-end.

### 1. Authentication

1. Open http://localhost:5173 — landing page with login form.
2. Sign in as `customer.demo@pawsettle.test` / `DemoPass123!`.
3. Verify: redirected to Dashboard, nav shows Dashboard/Pets/Claims.
4. Sign out. Navigate directly to `/app` — verify redirect to `/login`.

### 2. Pet Registration

1. Sign in as Customer. Go to Pets → "Register pet".
2. Fill in: Name = `Max`, Species = Dog, Birth date = past date, Policy start = today.
3. Submit. Verify: redirected to Pets list, card shows coverage dates.

### 3. Claim Submission

1. Go to Claims → "New claim" (or click "Submit claim" on a pet card).
2. Select a pet, fill dates within coverage, enter an amount, upload a PDF/image.
3. Submit. Verify: redirected to Claims list, new claim shows "Processing" status.
4. Wait ~5 seconds. Refresh. Verify: status changes to "In Review" (if dates are within coverage) or "Rejected" (if outside).

### 4. Duplicate Invoice

1. Submit another claim using the exact same invoice file.
2. Verify: error message about duplicate invoice (409 Conflict).

### 5. Support Review

1. Sign out. Sign in as `support.demo@pawsettle.test` / `DemoPass123!`.
2. Go to Support Queue. Select an "In Review" claim.
3. Verify: claim details, status timeline, and invoice preview are visible.
4. Click "Approve (A)" → "Yes, Confirm". Verify: success notice, claim status updates.
5. Select another "In Review" claim. Click "Reject (R)" without notes — verify error.
6. Add notes, reject. Verify: claim moves to Rejected.

### 6. Role Enforcement

1. As Customer, navigate to `/app/support/claims` — verify redirect to Dashboard.
2. As Support, verify "Claims" link is not in the nav (only "Support Queue").

---

## Project Structure

```
pawsettle/
├── backend/
│   ├── apps/
│   │   ├── users/       Authentication, roles, user model
│   │   ├── pets/        Pet registration, coverage
│   │   └── claims/      Claim lifecycle, FSM, review
│   ├── core/            Django settings, middleware, shared API utilities
│   └── pyproject.toml   Python dependencies (managed with uv)
├── frontend/
│   ├── src/
│   │   ├── api/         Axios client, endpoint functions, TypeScript contracts
│   │   ├── modules/     Feature pages
│   │   ├── shared/      UI components, design system, utilities
│   │   ├── store/       Pinia auth store
│   │   └── router/      Vue Router with guards
│   └── package.json
├── docker-compose.yml   5 services: db, redis, backend, worker, frontend
└── Makefile             Common dev commands
```

---

## Reviewer Notes

- **django-fsm deprecation warning:** The package emits a warning recommending migration to `viewflow.fsm`. This is acknowledged and intentionally kept for this submission — the FSM behavior is correct and the migration would be churn with no reviewer value.
- **PostgreSQL is canonical.** SQLite fallback exists only for CI/local test convenience via `ALLOW_SQLITE_FALLBACK=1`.
- **Error handling** is standardized: all API errors return `{ code, message, details }`. The frontend `normalizeApiError()` utility handles network errors, timeouts, HTTP status codes, and field-level validation errors with user-friendly messages.
