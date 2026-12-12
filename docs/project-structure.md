# Project Structure

This project uses a modular monolithic architecture with API versioning.

## Directory layout

```
chat-gemini-api-py/
├── core/                    # Core application setup
│   ├── config.py           # Environment and configuration loader
│   └── database.py         # SQLAlchemy engine, session, Base
├── shared/                  # Shared utilities across modules
│   └── utils/
│       └── security.py     # Password hashing, JWT token generation
├── modules/                 # Feature modules
│   ├── user/               # User module
│   │   ├── controllers.py  # FastAPI routes for auth
│   │   ├── services.py      # User business logic
│   │   ├── schemas.py      # Pydantic models for user
│   │   └── models.py       # SQLAlchemy User model
│   └── prompt/             # Prompt module
│       ├── controllers.py  # FastAPI routes for prompts
│       ├── services.py      # Prompt business logic
│       ├── schemas.py      # Pydantic models for prompts
│       └── models.py       # SQLAlchemy Prompt model
├── migrations/              # Alembic migration files
├── main.py                 # FastAPI app entry point
├── alembic.ini             # Alembic configuration
├── pyproject.toml          # Dependencies and task scripts
└── docs/                   # Documentation
```

## API versioning

All API routes are prefixed with `/api/v1`:

- `POST /api/v1/auth/register` — Register a new user
- `POST /api/v1/auth/login` — Login and get JWT token
- `GET /api/v1/prompts/` — List all prompts
- `POST /api/v1/prompts/` — Create a new prompt
- `PUT /api/v1/prompts/{id}` — Update a prompt
- `DELETE /api/v1/prompts/{id}` — Delete a prompt

The root path `/` returns a simple message and is not versioned.

## Adding a new module

To add a new module (e.g., `chat`):

1. Create the module directory:

```bash
mkdir -p modules/chat
```

2. Create the module files:

```bash
touch modules/chat/__init__.py
touch modules/chat/models.py
touch modules/chat/schemas.py
touch modules/chat/services.py
touch modules/chat/controllers.py
```

3. In `modules/chat/models.py`, define the SQLAlchemy model:

```python
from sqlalchemy import Column, Integer, String
from core.database import Base

class Chat(Base):
    __tablename__ = "chats"
    id = Column(Integer, primary_key=True, index=True)
    # ... columns
```

4. In `modules/chat/schemas.py`, define Pydantic models.

5. In `modules/chat/services.py`, define business logic functions.

6. In `modules/chat/controllers.py`, define FastAPI routes and import from `core.database` and `shared/utils` as needed.

7. In `main.py`, import the router and include it with the `/api/v1` prefix:

```python
from modules.chat.controllers import router as chat_router
app.include_router(chat_router, prefix="/api/v1")
```

8. Update `migrations/env.py` to import the new model so Alembic knows about it.

9. Generate and apply a migration:

```bash
uv run alembic revision --autogenerate -m "create chats table"
uv run alembic upgrade head
```

## Database migrations

Migrations are managed by Alembic and live in `migrations/`. See `docs/database-migrations.md` for details.

## Shared utilities

Place cross-cutting concerns in `shared/utils/`:

- `security.py` — password hashing, JWT tokens
- Add more as needed (e.g., `email.py`, `validation.py`)

## Configuration

Environment-specific configuration is loaded by `core/config.py`:

- `APP_ENV=dev` loads `.env.dev`
- `APP_ENV=prod` loads `.env.prod`

See `docs/docker-postgres-setup.md` for how the database connection works.
