---
description: Core engineering rules for ai-chat-engine when implementing features or fixing bugs.
---

# Project Engineering Rules

## 1. Targeted Context Only (Do Not Scan the Whole Repo)
- **Never** read or analyze unrelated files across the codebase before starting work.
- Read `.agent/skills/` first when relevant, then locate and read **only** the specific module, symbol, or line range needed for the task.

## 2. Feature Module Architecture
- Group new features by domain under `modules/<feature>/` (`*_controller.py`, `*_service.py`, `*_models.py`, `*_schemas.py`).
- **Thin controllers, focused services:** Keep HTTP routing, `Depends(get_db)`, and `HTTPException` in `*_controller.py`; put business logic and SQLAlchemy queries in `*_service.py`.
- Mount new routers in `main.py` under `/api/v1`.

## 3. Senior Engineering Standards
- **No duplication:** Extract shared helpers instead of copying logic across functions or modules.
- **Small, single-purpose functions:** Prefer early returns and shallow nesting.
- **Fail fast & validate:** Use Pydantic schemas for request/response boundaries and raise explicit `HTTPException`s with clear status codes.
- **Security:** Use `bcrypt` and `pyjwt` directly (never `passlib`). Never hardcode secrets or read `.env.dev`/`.env.prod` values into code.
- **Schema changes:** Always use Alembic (`uv run task migrate-create`, `uv run task migrate-up`) instead of `Base.metadata.create_all()`.

## 4. Bug Fixes
- Reproduce or trace the exact failing path first; keep the fix minimal, local, and free of unrelated refactors.
- Verify the change by running the relevant `uv run` command or server check after editing.
