# Task Scripts with taskipy

This project uses `taskipy` to define npm-like scripts in `pyproject.toml`. This makes common commands easier to remember and run.

## What is taskipy?

`taskipy` is a Python task runner that lets you define commands in `pyproject.toml` under `[tool.taskipy.tasks]`. It’s similar to `scripts` in `package.json` for Node.js projects.

## Installation

`taskipy` is already added as a dependency in `pyproject.toml`:

```toml
dependencies = [
    # ...
    "taskipy>=1.14.0",
]
```

## Defined tasks

All tasks are defined in `pyproject.toml` under `[tool.taskipy.tasks]`:

| Task | Command | Description |
|------|---------|-------------|
| `dev` | `APP_ENV=dev uv run python main.py` | Start the FastAPI dev server |
| `migrate-up` | `APP_ENV=dev uv run alembic upgrade head` | Apply all pending migrations |
| `migrate-down` | `APP_ENV=dev uv run alembic downgrade -1` | Rollback one migration |
| `migrate-base` | `APP_ENV=dev uv run alembic downgrade base` | Rollback all migrations |
| `migrate-create` | `APP_ENV=dev uv run alembic revision --autogenerate -m 'description'` | Create a new migration (autogenerate) |
| `migrate-history` | `APP_ENV=dev uv run alembic history` | Show migration history |
| `migrate-current` | `APP_ENV=dev uv run alembic current` | Show current migration revision |
| `docker-up` | `docker compose up -d db` | Start Postgres in Docker |
| `docker-down` | `docker compose down` | Stop Postgres container |
| `docker-logs` | `docker compose logs -f db` | Follow Postgres logs |
| `docker-reset` | `docker compose down -v` | Stop and delete Postgres volume/data |

## Running tasks

Use `uv run task <task-name>`:

```bash
uv run task dev
uv run task migrate-up
uv run task docker-up
```

## Common workflows

### Start the full dev stack

```bash
uv run task docker-up
uv run task migrate-up
uv run task dev
```

### Reset database and re-apply migrations

```bash
uv run task docker-reset
uv run task docker-up
uv run task migrate-up
```

### Check migration status

```bash
uv run task migrate-history
uv run task migrate-current
```

### Rollback one migration

```bash
uv run task migrate-down
```

## Custom migration messages

The `migrate-create` task uses a generic description. For custom messages, run alembic directly:

```bash
uv run alembic revision --autogenerate -m "add column to users"
```

## Production

These tasks default to `APP_ENV=dev`. For production, run commands directly with `APP_ENV=prod`:

```bash
APP_ENV=prod uv run alembic upgrade head
APP_ENV=prod uv run python main.py
```

## Why APP_ENV=dev in tasks?

`config.py` uses `APP_ENV` to decide which env file to load:

- `APP_ENV=dev` → loads `.env.dev` (local Docker Postgres)
- `APP_ENV=prod` → loads `.env.prod` (production secrets)

Tasks are for local development, so they default to `dev`.
