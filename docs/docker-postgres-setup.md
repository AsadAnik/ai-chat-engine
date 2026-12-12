# Docker Postgres Setup

This guide explains how the local PostgreSQL database is run with Docker Compose and how the FastAPI app connects to it.

## What Docker is doing here

`docker-compose.yml` defines only the database service right now. It does not run the FastAPI app yet.

The `db` service:

- Uses the `postgres:18-alpine` image.
- Creates a PostgreSQL container.
- Initializes the database using environment variables:
  - `POSTGRES_USER=admin`
  - `POSTGRES_PASSWORD=secretpassword`
  - `POSTGRES_DB=my_chat_gemini_api_db`
- Publishes container port `5432` to host port `5432`.
- Stores data in the named volume `pgdata`, mounted at `/var/lib/postgresql` for the Postgres 18+ layout, so data survives container restarts.

Important: these are local development credentials only. Do not reuse them in production.

## Files involved

- `docker-compose.yml` — defines and runs the Postgres container.
- `.env.dev` — local/dev environment variables, including `DATABASE_URL`.
- `.env.prod` — production placeholders; no real connection string yet.
- `config.py` — chooses `.env.{APP_ENV}` and exposes config values.
- `database.py` — creates the SQLAlchemy engine/session from `DATABASE_URL`.
- `models.py` — defines `User` and `Prompt` tables.
- `migrations/` — Alembic migration files; schema changes are applied via `uv run alembic upgrade head`.
- `main.py` — starts Uvicorn (no longer calls `create_all`).

## Connection flow

1. `APP_ENV=dev` makes `config.py` load `.env.dev`.
2. `.env.dev` provides `DATABASE_URL`, currently pointing to `localhost:5432`.
3. `database.py` reads `DATABASE_URL` from `config.py` and creates a SQLAlchemy engine.
4. FastAPI endpoints receive a DB session through `get_db()`.
5. Controllers call services; services use the session to query/update `models.py` tables.
6. Schema changes are applied via Alembic migrations (`uv run alembic upgrade head`), not `create_all`.

`localhost:5432` works because the FastAPI app runs on your Mac and Docker publishes Postgres to the Mac's localhost. If the app itself is later moved into Docker, it must use the Compose service name `db` instead of `localhost`.

## Run it

Start Postgres:

```bash
docker compose up -d db
docker compose ps
docker compose logs -f db
```

Wait for Postgres to be ready, then apply migrations and run the API:

```bash
APP_ENV=dev uv run alembic upgrade head
APP_ENV=dev uv run python main.py
```

Alternative with the FastAPI CLI:

```bash
APP_ENV=dev uv run fastapi dev
```

Check the API:

```bash
curl http://localhost:8080/
```

Check the database directly:

```bash
docker compose exec db psql -U admin -d my_chat_gemini_api_db -c "select 1;"
```

## Stop and reset

Stop the container but keep data:

```bash
docker compose down
```

Stop the container and delete the Postgres volume/data:

```bash
docker compose down -v
```

## Troubleshooting

- Postgres 18 volume error: if logs mention `pg_ctlcluster` or major-version-specific directories, make sure the volume is mounted at `/var/lib/postgresql`, not `/var/lib/postgresql/data`. If the volume was already created with the old mount, recreate it with `docker compose down -v` and then `docker compose up -d db`.
- Port already in use: if local Postgres or another service uses `5432`, change Compose to `"5433:5432"` and update `.env.dev` to use `localhost:5433`.
- App cannot connect: run `docker compose logs -f db`, confirm `APP_ENV=dev`, and confirm `DATABASE_URL` in `.env.dev`.
- Tables missing: schema is managed by Alembic; run `APP_ENV=dev uv run alembic upgrade head` after Postgres is ready.
- Later containerized app: use `DATABASE_URL=postgresql://admin:secretpassword@db:5432/my_chat_gemini_api_db` inside Compose, because `localhost` inside a container refers to that container.

## Next steps

- Alembic migrations are configured; see `docs/database-migrations.md` for commands and troubleshooting.
- Add an `app` service to Compose with a `Dockerfile` if you want the API containerized too.
- Add a Postgres healthcheck so the app waits for the database before starting.
