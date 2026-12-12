# Implementation Plan: `ai-chat-engine`

This plan outlines the roadmap to evolve the current FastAPI project into **`ai-chat-engine`**: a multi-provider AI chat backend with authentication, service/model integrations, PostgreSQL + Qdrant storage, a built-in HTML chat UI, and AWS deployment.

---

## 1. Target System Architecture

| Layer | Technology | Responsibility |
| :--- | :--- | :--- |
| **API Framework** | FastAPI + Uvicorn | REST endpoints, Swagger docs, HTML UI serving |
| **LLM Gateway** | `litellm` | Unified interface for Gemini, OpenAI, DeepSeek, and free/local models |
| **Relational DB** | PostgreSQL + SQLAlchemy + Alembic | Users, auth, service/integration configs, chat sessions & messages |
| **Vector DB** | Qdrant (`qdrant-client`) | Document embeddings (RAG) and per-user semantic memory |
| **Auth** | `bcrypt` + `PyJWT` | Registration, login, JWT-protected routes |
| **Deployment** | Docker + AWS EC2 (or EC2 + Qdrant Cloud / Neon) | Free-tier friendly cloud hosting |

---

## 2. Database Responsibility Split

- **PostgreSQL (Source of Truth):**
  - `users`: accounts, hashed passwords
  - `prompts`: saved prompt templates
  - `services`: supported AI providers/models & chat app integrations
  - `chat_sessions` & `chat_messages`: ordered conversation history
- **Qdrant (Vector Search & AI Memory):**
  - `knowledge_base` collection: chunked documents + embeddings, filtered by `user_id` in payload
  - `chat_memory` collection: long-term semantic memory across conversations

---

## 3. Phased Implementation Roadmap

### Phase 1: Project Rename & Multi-Provider AI Chat (`modules/ai_chat/`)
1. Rename project to `ai-chat-engine` in `pyproject.toml`.
2. Install `litellm`:
   ```bash
   uv add litellm
   ```
3. Create `modules/ai_chat/`:
   - `ai_chat_schemas.py`: `ChatRequest` (`message`, `model`, `api_key`, `system_prompt`, `temperature`), `ChatResponse`.
   - `ai_chat_service.py`: `generate_chat_reply()` using `litellm.completion(...)`.
   - `ai_chat_controller.py`:
     - `POST /api/v1/ai-chat/` — JSON chat endpoint
     - `GET /api/v1/ai-chat/ui` — Simple HTML interface for API key, model selection, and chatting
4. Mount `ai_chat_router` in `main.py` under `/api/v1`.

---

### Phase 2: Auth Protection & Services List
1. **Protect routes with JWT:**
   - Add a `get_current_user` dependency in `modules/user/utils/security.py` to decode Bearer tokens.
   - Lock down `/api/v1/prompts/` and `/api/v1/ai-chat/` so only authenticated users can access them.
2. **Services / Integrations endpoint:**
   - Add a `GET /api/v1/services/` endpoint returning available AI providers, models (Gemini, OpenAI, DeepSeek), and chat app integrations.

---

### Phase 3: Chat History in PostgreSQL
1. Fix model imports in `migrations/env.py` (`user_models`, `prompt_models`).
2. Add `ChatSession` and `ChatMessage` models in `modules/ai_chat/ai_chat_models.py`.
3. Generate and apply Alembic migration (`uv run task migrate-create` -> `uv run task migrate-up`).
4. Save user & AI messages to PostgreSQL on each `/api/v1/ai-chat/` request.

---

### Phase 4: Qdrant Vector DB & RAG
1. Add `qdrant` service to `docker-compose.yml` (`qdrant/qdrant:latest`, ports `6333:6333`).
2. Install Qdrant client:
   ```bash
   uv add qdrant-client
   ```
3. Create `core/qdrant.py` to initialize `QdrantClient` using `QDRANT_URL` and `QDRANT_API_KEY` from `core/config.py`.
4. Build document ingestion & semantic search:
   - Embed text chunks using `litellm.embedding(...)`.
   - Store vectors + `user_id` metadata in Qdrant.
   - Retrieve top-k relevant chunks before calling the LLM in `ai_chat_service.py`.

---

### Phase 5: Free-Tier AWS Deployment
1. Add a `Dockerfile` for the FastAPI app.
2. **Recommended Free-Tier Split:**
   - **FastAPI** on AWS EC2 (`t2.micro` / `t3.micro` with 2 GB swap)
   - **Qdrant** on Qdrant Cloud Free Tier (1 GB)
   - **PostgreSQL** on Neon or Supabase Free Tier
3. Configure `.env.prod` with production `DATABASE_URL`, `QDRANT_URL`, `QDRANT_API_KEY`, and `SECRET_KEY`.
