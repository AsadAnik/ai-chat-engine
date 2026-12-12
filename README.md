# START PROJECT WITH
- `uv run fastapi dev`

# NEW PROJECT RUN COMMAND
- `uv run python main.py`

# ENVIRONMENT
- `APP_ENV=dev` loads `.env.dev`.
- `APP_ENV=prod` loads `.env.prod`.
- Dev defaults to the local Docker Postgres from `docker-compose.yml`.

# DATABASE MIGRATIONS
- Alembic is configured in `migrations/`.
- Create migration: `uv run alembic revision --autogenerate -m "description"`
- Apply migrations: `uv run alembic upgrade head`
- Rollback one: `uv run alembic downgrade -1`
- See `docs/database-migrations.md` for full setup and troubleshooting.
