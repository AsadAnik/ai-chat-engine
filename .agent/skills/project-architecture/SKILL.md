---
name: project-architecture
description: High-level architecture, core configuration, database session lifecycle, API versioning, Jinja2 template routes, and uv/taskipy/Docker developer workflow for ai-chat-engine. Use when orienting in the codebase, modifying core/, main.py, or running dev/docker tasks.
---

# Project Architecture (`ai-chat-engine`)

FastAPI + SQLAlchemy + Alembic + PostgreSQL (Docker) + Jinja2 templates, managed with `uv` and `taskipy`.

## Directory Layout

- `main.py`: FastAPI app entrypoint. Mounts API routers under `/api/v1` and serves Jinja2 HTML pages (`/`, `/login`, `/register`, `/dashboard`, `/settings`) from `templates/`.
- `core/`:
  - `core/config.py`: Loads `.env.{APP_ENV}` (default `APP_ENV=dev`) via `python-dotenv`. Fails fast with `RuntimeError` if `DATABASE_URL` or `SECRET_KEY` is missing.
  - `core/database.py`: Initializes SQLAlchemy `engine`, `SessionLocal`, `Base`, and the `get_db()` generator dependency.
- `modules/`: Feature-based domain modules (`user/`, `prompt/`). Each module groups its own controller, service, models, schemas, and utils.
- `migrations/`: Alembic schema migrations.
- `templates/`: Jinja2 HTML templates (`base.html`, `login.html`, `register.html`, `dashboard.html`, `settings.html`).
- `docs/`: Architecture and planning documentation.

## Developer Workflow (`uv` + `taskipy`)

All commands are defined in `pyproject.toml` under `[tool.taskipy.tasks]`:

- Start PostgreSQL: `uv run task docker-up`
- Stop PostgreSQL: `uv run task docker-down`
- View DB logs: `uv run task docker-logs`
- Reset DB volume: `uv run task docker-reset`
- Run dev server (`localhost:8080`, reload): `uv run task dev`
