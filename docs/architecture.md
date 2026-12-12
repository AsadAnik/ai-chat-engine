# Architecture Case Study: `chat-gemini-api-py`

This document explains the architectural choices behind `chat-gemini-api-py`, how the codebase is structured, and **why** each decision was made as the project evolved from a flat single-file FastAPI prototype into a modular, production-style backend.

---

## 1. High-Level Overview

`chat-gemini-api-py` is a REST API built with **FastAPI**, **SQLAlchemy**, **Alembic**, and **PostgreSQL** (via Docker), managed with **`uv`** and **`taskipy`**.

```text
main.py (App entrypoint & router mounting under /api/v1)
├── core/
│   ├── config.py        # Environment-aware configuration (.env.dev / .env.prod)
│   └── database.py      # SQLAlchemy engine, SessionLocal, Base, get_db dependency
├── modules/
│   ├── user/            # Auth & User feature module
│   │   ├── user_controller.py
│   │   ├── user_service.py
│   │   ├── user_models.py
│   │   ├── user_schemas.py
│   │   └── utils/security.py
│   └── prompt/          # Prompt CRUD feature module
│       ├── prompt_controller.py
│       ├── prompt_service.py
│       ├── prompt_models.py
│       └── prompt_schemas.py
└── migrations/          # Alembic database schema migrations
```

---

## 2. Key Architectural Decisions (The "Why")

### Decision 1: Feature-Based Modular Structure (`modules/`)

**What we did:**  
Instead of grouping files by technical layer at the root (`models.py`, `schemas.py`, `routers/`, `services/`), we grouped everything by business domain inside `modules/user/` and `modules/prompt/`.

**Why we did it:**
- **Cohesion:** When working on the `prompt` feature, all related files (`prompt_controller.py`, `prompt_service.py`, `prompt_models.py`, `prompt_schemas.py`) live together. You don't have to jump across four top-level directories to trace one endpoint.
- **Scalability:** Adding a new feature (e.g., `chat` or `billing`) means adding a new folder under `modules/` without bloating shared root files.
- **Explicit naming:** Prefixing files (`user_controller.py`, `prompt_service.py`) avoids tab/search ambiguity when multiple modules are open in an IDE.

---

### Decision 2: Controller–Service Separation

**What we did:**  
Each module separates HTTP handling (`*_controller.py`) from business logic and database queries (`*_service.py`).

- **Controllers (`*_controller.py`):** Define FastAPI `APIRouter` routes, parse request bodies/query params with Pydantic schemas, inject `db: Session = Depends(get_db)`, handle HTTP status codes (`HTTPException`), and return response models.
- **Services (`*_service.py`):** Contain pure business logic and SQLAlchemy operations (`create_prompt`, `login_user`, `create_user`, etc.).

**Why we did it:**
- **Thin controllers:** HTTP concerns (routing, status codes, dependency injection) stay decoupled from database/business rules.
- **Reusability & Testability:** Service functions can be called from other services, background jobs, or unit tests without spinning up an HTTP request.

---

### Decision 3: Centralized Core Layer (`core/config.py` & `core/database.py`)

**What we did:**  
Moved environment loading and database setup out of `main.py` into `core/`.

- `core/config.py` checks `APP_ENV` (defaulting to `dev`) and loads `.env.{APP_ENV}` (e.g., `.env.dev`, `.env.prod`) via `python-dotenv`.
- `core/database.py` validates `DATABASE_URL`, initializes the SQLAlchemy `engine` and `SessionLocal`, and provides the `get_db()` generator dependency.

**Why we did it:**
- **Environment isolation:** Switching between development and production settings only requires changing `APP_ENV` rather than editing code.
- **Fail-fast startup:** Raising `RuntimeError` immediately if `DATABASE_URL` or `SECRET_KEY` is missing prevents silent misconfiguration.
- **Single source of truth:** Every module shares the same `Base` and `get_db` session lifecycle.

---

### Decision 4: Versioned API Prefix (`/api/v1`)

**What we did:**  
In `main.py`, routers are mounted with `prefix="/api/v1"`:
- `/api/v1/auth/...`
- `/api/v1/prompts/...`

**Why we did it:**
- **Backward compatibility:** If breaking changes are introduced later, `/api/v2` can be added alongside `/api/v1` without breaking existing clients.

---

### Decision 5: Alembic Migrations Over `Base.metadata.create_all()`

**What we did:**  
Replaced automatic `models.Base.metadata.create_all(bind=engine)` in `main.py` with **Alembic** (`migrations/`).

**Why we did it:**
- **`create_all()` limitation:** `create_all()` only creates missing tables—it cannot alter existing columns, add indexes, or safely evolve a live database schema.
- **Versioned schema history:** Alembic tracks every schema change as a reversible migration script (`upgrade` / `downgrade`), making team collaboration and production deployments predictable.

---

### Decision 6: Direct `bcrypt` + `PyJWT` in `modules/user/utils/security.py`

**What we did:**  
Used `bcrypt` directly for password hashing/verification and `pyjwt` for JWT token creation, instead of `passlib`.

**Why we did it:**
- **Compatibility:** `passlib` is unmaintained and breaks with `bcrypt >= 4.0` (throwing false `ValueError: password cannot be longer than 72 bytes` errors on short passwords). Using `bcrypt` directly removes the broken abstraction layer and keeps dependencies minimal.

---

### Decision 7: `uv` + `taskipy` + Docker Compose Developer Workflow

**What we did:**  
Standardized package management with `uv`, database hosting with `docker-compose.yml` (PostgreSQL 16 Alpine), and common commands in `pyproject.toml` under `[tool.taskipy.tasks]`.

**Why we did it:**
- **Reproducible environments:** `uv.lock` locks exact dependency versions.
- **Ergonomic CLI:** Developers can run `uv run task dev`, `uv run task migrate-up`, or `uv run task docker-up` instead of memorizing long flags and environment prefixes.
