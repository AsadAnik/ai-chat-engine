# Feature Plan: Multi-Model AI Chat Resource (`modules/chat/`)

This plan outlines how to add a **multi-model AI chat REST API** to `ai-chat-engine` using **Pollinations.ai** (free, no API key required to start) while keeping the architecture clean enough to plug in other providers (Gemini, OpenAI, Groq, Ollama) later.

---

## 1. Which Free Models Should You Use?

For learning AI engineering and building a multi-model chat API:

- **Pollinations.ai Text API** (`https://text.pollinations.ai/openai`)
  - **Why:** Completely free, no credit card or API key required to get started, and uses an **OpenAI-compatible** request/response format.
  - **Good free models available via Pollinations:**
    - `openai` (GPT-4o-mini / GPT-4o-level general chat)
    - `mistral` (fast, great for general text & instruction following)
    - `llama` (Meta Llama, strong open-weights baseline)
    - `deepseek` (strong reasoning & coding)
    - `gemini` (Google Gemini via Pollinations)
- **Future/Optional Free Tiers:** Once you want your own API keys, **Google Gemini API** (free tier) and **Groq** (very fast Llama/Mixtral free tier) are great next steps.

---

## 2. Architecture Overview (`modules/chat/`)

Follow the project's feature-module pattern:

```text
modules/chat/
├── __init__.py
├── chat_controller.py   # FastAPI routes under /api/v1/chat
├── chat_service.py      # Business logic, DB persistence, calling LLM provider
├── chat_models.py       # SQLAlchemy models (ChatSession, ChatMessage)
├── chat_schemas.py      # Pydantic request/response schemas
└── providers/           # LLM provider abstraction (Strategy pattern)
    ├── __init__.py
    ├── base.py          # BaseLLMProvider interface
    └── pollinations.py  # Pollinations.ai HTTP client (httpx)
```

### Why a `providers/` folder?
- Your `chat_service.py` calls `provider.generate(messages, model)` without caring *which* AI service is behind it.
- Today it's `PollinationsProvider`. Tomorrow you can add `GeminiProvider` or `GroqProvider` without rewriting your controller or database logic.

---

## 3. Database Design (`chat_models.py`)

Two simple tables linked to `users`:

1. **`chat_sessions`**
   - `id` (UUID or Integer PK)
   - `user_id` (FK -> `users.id`)
   - `title` (String, optional, e.g. first few words of the prompt)
   - `model` (String, default `"openai"`)
   - `created_at` (DateTime)

2. **`chat_messages`**
   - `id` (Integer PK)
   - `session_id` (FK -> `chat_sessions.id`)
   - `role` (String: `"system"`, `"user"`, `"assistant"`)
   - `content` (Text)
   - `model` (String, which model generated this response)
   - `created_at` (DateTime)

---

## 4. REST API Endpoints (`chat_controller.py`)

Mounted in `main.py` at `/api/v1`:

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/v1/chat/models` | List available free models (e.g. `openai`, `mistral`, `llama`, `deepseek`) |
| `POST` | `/api/v1/chat/completions` | Send a prompt + `model` (and optional `session_id`), get AI response |
| `GET` | `/api/v1/chat/sessions` | List the current user's chat sessions |
| `GET` | `/api/v1/chat/sessions/{id}` | Get full message history for a session |

### Example Request (`POST /api/v1/chat/completions`)
```json
{
  "model": "mistral",
  "message": "Explain what a vector database is in 3 sentences.",
  "session_id": null
}
```

### Example Response
```json
{
  "session_id": 1,
  "model": "mistral",
  "reply": "A vector database stores data as high-dimensional numerical vectors..."
}
```

---

## 5. Step-by-Step Implementation Order

1. **Add `httpx`** to `pyproject.toml` (`uv add httpx`) for async/sync HTTP calls to Pollinations.ai.
2. **Create `modules/chat/providers/base.py` & `pollinations.py`**:
   - Send `POST https://text.pollinations.ai/openai` with `{"model": model, "messages": messages}`.
   - Parse and return the assistant's reply text.
3. **Create `modules/chat/chat_models.py`** and run Alembic migrations:
   - `uv run task migrate-create`
   - `uv run task migrate-up`
4. **Create `modules/chat/chat_schemas.py`** for request/response validation (including allowed model names).
5. **Create `modules/chat/chat_service.py`** to:
   - Create or load a `ChatSession`.
   - Save the user's message.
   - Fetch recent conversation history (context window) and send it to the chosen model.
   - Save and return the assistant's reply.
6. **Create `modules/chat/chat_controller.py`** and mount `chat_router` in `main.py`.
7. **Test** via Swagger UI at `http://localhost:8080/docs`.
