# Database Migrations

This project uses Alembic for database migrations. Schema changes are versioned, reviewable, and reversible.

## Current setup

- Alembic is installed as a dependency.
- Migration files live in `migrations/` (renamed from `alembic/`).
- `alembic.ini` points to `script_location = %(here)s/migrations`.
- `migrations/env.py`:
  - Imports `DATABASE_URL` from `config.py`.
  - Imports `models` so all tables are registered on `Base.metadata`.
  - Sets `target_metadata = models.Base.metadata`.
  - Builds the engine from `DATABASE_URL` instead of `alembic.ini`.
- `main.py` has `models.Base.metadata.create_all()` commented out — migrations handle schema now.
- Two manual migration files exist (one per table):
  - `migrations/versions/88a79d81e531_create_users_table.py`
  - `migrations/versions/33358c5b8c12_create_prompts_table.py`

## Files

- `alembic.ini` — Alembic configuration (script location, logging).
- `migrations/env.py` — loads config, database URL, and models.
- `migrations/script.py.mako` — template for new migration files.
- `migrations/versions/*.py` — individual migration files (upgrade/downgrade).

## Commands

### Create a new migration (manual)

Use this when you want to write the migration yourself:

```bash
uv run alembic revision -m "description"
```

Then edit the generated file to fill in `upgrade()` and `downgrade()`.

### Create a new migration (autogenerate)

Use this to compare `models.py` against the database and generate a migration automatically:

```bash
uv run alembic revision --autogenerate -m "description"
```

Review the generated file in `migrations/versions/` before applying.

### Apply migrations

```bash
uv run alembic upgrade head
```

This runs all pending migrations.

### Rollback one migration

```bash
uv run alembic downgrade -1
```

### Rollback to base (no migrations)

```bash
uv run alembic downgrade base
```

### Show migration history

```bash
uv run alembic history
```

### Show current revision

```bash
uv run alembic current
```

## With environment variables

The `APP_ENV` variable selects which env file to load (`.env.dev` or `.env.prod`), which in turn provides `DATABASE_URL`.

```bash
APP_ENV=dev uv run alembic upgrade head
APP_ENV=prod uv run alembic upgrade head
```

## Rules

- Do not edit migration files after they have been applied; create a new revision instead.
- Keep model changes and the matching migration in the same change.
- Store database URLs and secrets only in env files or a secrets manager, never inside migrations.
- When using `--autogenerate`, always review the generated file before applying.

## Troubleshooting

### Migration chain broken (missing revision)

If Alembic complains about a missing revision ID, the database `alembic_version` table references a migration file that no longer exists. Clear it:

```bash
docker compose exec db psql -U admin -d my_chat_gemini_api_db -c "DELETE FROM alembic_version;"
```

Then re-apply migrations:

```bash
uv run alembic upgrade head
```

### Tables already exist when applying migration

If tables were created outside of Alembic (e.g., by `create_all`), drop them manually before applying migrations:

```bash
docker compose exec db psql -U admin -d my_chat_gemini_api_db -c "DROP TABLE IF EXISTS users CASCADE;"
docker compose exec db psql -U admin -d my_chat_gemini_api_db -c "DROP TABLE IF EXISTS prompts CASCADE;"
```

Then re-apply migrations.

### Verify table schema

```bash
docker compose exec db psql -U admin -d my_chat_gemini_api_db -c "\dt"
docker compose exec db psql -U admin -d my_chat_gemini_api_db -c "\d users"
docker compose exec db psql -U admin -d my_chat_gemini_api_db -c "\d prompts"
```

## Workflow

1. Make a model change in `models.py`.
2. Run `uv run alembic revision --autogenerate -m "describe change"`.
3. Review the generated migration file.
4. Run `uv run alembic upgrade head`.
5. Verify the change with `\d <table>` in psql.
6. Commit both the model change and the migration file together.
