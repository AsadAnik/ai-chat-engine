---
name: feature-module
description: Conventions and patterns for building or modifying feature modules under modules/<feature>/ in ai-chat-engine. Use when adding new endpoints, services, SQLAlchemy models, Pydantic schemas, or auth logic.
---

# Feature Module Conventions (`modules/<feature>/`)

Features are organized by business domain under `modules/` rather than by technical layer at the root.

## Standard Module Structure

For a feature `<name>` (e.g., `user`, `prompt`):

```text
modules/<name>/
├── __init__.py
├── <name>_controller.py   # FastAPI APIRouter, request/response schemas, Depends(get_db), HTTPException
├── <name>_service.py      # Business logic & SQLAlchemy queries (pure functions, no HTTP concerns)
├── <name>_models.py       # SQLAlchemy ORM models inheriting from core.database.Base
├── <name>_schemas.py      # Pydantic v2 request/response schemas
└── utils/                 # Optional module-specific helpers (e.g., modules/user/utils/security.py)
```

## Key Rules

1. **Controller–Service Separation**:
   - Controllers (`*_controller.py`) handle routing, Pydantic validation, `db: Session = Depends(get_db)`, HTTP status codes, and `HTTPException`.
   - Services (`*_service.py`) contain business logic and database operations so they can be reused or tested without HTTP.
2. **Router Mounting**:
   - Export `router = APIRouter(...)` from `<name>_controller.py` and mount it in `main.py` with `app.include_router(<name>_router, prefix="/api/v1")`.
3. **Security (`modules/user/utils/security.py`)**:
   - Use `bcrypt` directly for password hashing/verification (do not use `passlib`, which breaks with `bcrypt >= 4.0`).
   - Use `pyjwt` for JWT token creation/verification.
