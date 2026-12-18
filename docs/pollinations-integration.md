# Pollinations.ai Integration Guide & Architecture

This document explains **why** we chose Pollinations.ai for `ai-chat-engine`, **how** we designed the integration so it stays decoupled from our core chat logic, and **how** it is implemented.

---

## 1. Why Pollinations.ai?

- **Free & accessible for learning:** Provides free access to multiple LLMs (`openai/gpt-5.4-nano`, `openai/gpt-5.4-mini`, `google/gemini-2.5-flash-lite`, `mistralai/mistral-small-4`, `deepseek/deepseek-v4.1-flash-1017`) with a free API key from [enter.pollinations.ai](https://enter.pollinations.ai).
- **OpenAI-compatible API:** Uses the standard `/v1/chat/completions` request/response format (`model`, `messages`, `choices[0].message.content`), so the concepts you learn here transfer directly to OpenAI, Groq, OpenRouter, and local vLLM/Ollama servers.
- **Multi-model support:** A single endpoint lets users pick different models per request.

---

## 2. Design & Thinking (Strategy Pattern)

Instead of calling `httpx.post("https://gen.pollinations.ai/...")` directly inside `chat_service.py`, we separated the LLM client into `modules/chat/providers/`:

```text
modules/chat/
├── chat_controller.py          # HTTP layer (/api/v1/chat/*)
├── chat_service.py             # Session & message persistence, context window
└── providers/
    ├── base.py                 # BaseLLMProvider (abstract interface)
    └── pollinations.py         # PollinationsProvider (concrete implementation)
```

### Why this matters
- `chat_service.py` only depends on `BaseLLMProvider.generate(messages, model)`.
- Adding another provider later (e.g., `GeminiProvider`, `GroqProvider`, or `OllamaProvider`) requires zero changes to `chat_controller.py` or `chat_models.py`.

---

## 3. Implementation Details

### Configuration (`core/config.py` & `.env.dev`)
- `POLLINATIONS_API_KEY` is loaded from `.env.{APP_ENV}` via `core/config.py`.
- `CONTEXT_WINDOW_LIMIT` controls how many past messages from `chat_messages` are sent as conversation context.

### Provider (`modules/chat/providers/pollinations.py`)
- **Endpoint:** `https://gen.pollinations.ai/v1/chat/completions`
- **Auth:** `Authorization: Bearer {POLLINATIONS_API_KEY}`
- **Async HTTP:** Uses `async with httpx.AsyncClient(timeout=self.timeout) as client:` so FastAPI's event loop is not blocked while waiting for the LLM response.
- **Error surfacing:** Checks `if response.is_error:` and raises `ValueError(f"Pollinations {response.status_code}: {response.text}")` so upstream errors are visible in API responses.

### Chat Pipeline (`modules/chat/chat_service.py`)
1. Validate `payload.model` against `ALLOWED_MODEL_IDS`.
2. Load an existing `ChatSession` (or create a new one, saving `system_prompt` if provided).
3. Save the user's message to `chat_messages`.
4. Query the last `CONTEXT_WINDOW_LIMIT` messages for that session and format them as `[{"role": ..., "content": ...}]`.
5. Call `await llm.generate(messages=messages, model=payload.model)`.
6. Save the assistant's reply to `chat_messages` and return `ChatCompletionResponse`.
