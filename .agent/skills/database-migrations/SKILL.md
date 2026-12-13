---
name: database-migrations
description: Alembic database migration workflow and PostgreSQL Docker setup for ai-chat-engine. Use when adding or modifying SQLAlchemy models or running schema migrations.
---

# Database & Alembic Migrations

Schema changes are managed with **Alembic** (`migrations/`) instead of `Base.metadata.create_all()`.

## Workflow

1. **Ensure PostgreSQL is running**:
   ```bash
   uv run task docker-up
   ```
2. **Edit or add SQLAlchemy models** in `modules/<feature>/<feature>_models.py` (inheriting from `core.database.Base`).
3. **Generate a migration** (review the generated file in `migrations/versions/`):
   ```bash
   uv run task migrate-create
   ```
4. **Apply migrations**:
   ```bash
   uv run task migrate-up
   ```

## Other Migration Commands

- Roll back one revision: `uv run task migrate-down`
- Roll back to base: `uv run task migrate-base`
- Check current revision: `uv run task migrate-current`
- View migration history: `uv run task migrate-history`
