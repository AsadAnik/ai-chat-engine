# AI Chat Engine (`ai-chat-engine`)

A modular, production-style **FastAPI + PostgreSQL + SQLAlchemy + Alembic** backend for multi-model AI chat, user authentication, and prompt management.

---

## Key Features

- **JWT Authentication (`modules/auth/`):** User registration, login, `bcrypt` password hashing, `PyJWT` access tokens, and router-level `get_current_user` protection.
- **Multi-Model AI Chat (`modules/chat/`):** OpenAI-compatible chat completions backed by **Pollinations.ai** (`PollinationsProvider`), persistent `ChatSession` & `ChatMessage` history, and configurable `CONTEXT_WINDOW_LIMIT`.
- **Prompt Management (`modules/prompt/`):** CRUD endpoints for reusable prompts.
- **Database & Migrations:** PostgreSQL 18 (Docker) with Alembic schema migrations.
- **Developer Workflow:** Managed with `uv` and `taskipy`.

---

## Quick Start

1. **Start PostgreSQL (Docker):**
   ```bash
   uv run task docker-up
   ```
2. **Run database migrations:**
   ```bash
   uv run task migrate-up
   ```
3. **Start the development server:**
   ```bash
   uv run task dev
   ```
4. **Explore the API:** Open [http://localhost:8080/docs](http://localhost:8080/docs).

---

## Documentation & Case Studies (`docs/`)

### Architecture & Setup
- [Architecture Case Study: Why & How](docs/architecture.md)
- [Project Structure Guide](docs/project-structure.md)
- [Docker & PostgreSQL Setup](docs/docker-postgres-setup.md)
- [Database Migrations (Alembic) Guide](docs/database-migrations.md)
- [Taskipy Scripts Reference](docs/task-scripts.md)
- [Rate Limiting Guide (`slowapi`)](docs/rate-limiting.md)

### AI & Feature Plans
- [Multi-Model AI Chat Feature Plan](docs/ai-chat-plan.md)
- [Pollinations.ai Integration Guide & Architecture](docs/pollinations-integration.md)
- [AI Engine Starter Plan](docs/ai-engine-starter-plan.md)
- [API Key Management Plan](docs/api-key-plan.md)
- [UI Templates Plan](docs/ui-templates-plan.md)
