# SSE Streaming Guide (`Server-Sent Events`)

This document explains **why** we use **Server-Sent Events (SSE)** for AI chat streaming, **what problem** it solves, its **benefits**, and a **high-level implementation guide** for `ai-chat-engine`.

---

## 1. The Problem With Standard HTTP Responses

In a non-streaming `POST /api/v1/chat/completions` request:
1. The user sends a message.
2. FastAPI waits for Pollinations.ai to finish generating the **entire** answer (which can take 5–20+ seconds for long responses).
3. The user stares at a loading spinner (`...`) until the full JSON arrives.

---

## 2. Why We Chose SSE (Over WebSockets or Polling)

- **Built on standard HTTP:** Works over normal `POST` / `GET` requests, passes through proxies/CDNs easily, and works with your existing JWT `Authorization: Bearer <token>` header.
- **Simpler than WebSockets:** Chat is mostly one-way streaming per turn (client sends one prompt → server streams tokens back). WebSockets add connection-state complexity we don't need here.
- **Industry standard for LLMs:** OpenAI, Anthropic, Gemini, and Pollinations.ai all use SSE (`text/event-stream`) when `"stream": true` is enabled.

---

## 3. Key Benefits

- **Instant Time-To-First-Token (TTFT):** Users see the first words within ~300–500ms instead of waiting 10+ seconds.
- **Better Perceived Performance:** Word-by-word rendering feels fast and responsive, even for long code or markdown answers.
- **Clean Persistence:** You still collect the streamed chunks on the backend and save the complete `assistant` message to PostgreSQL once the stream finishes.

---

## 4. High-Level Implementation Guide

### Step 1: Provider (`modules/chat/providers/pollinations.py`)
Add an async generator method (e.g. `generate_stream(messages, model)`) that:
1. Sends `"stream": True` in the JSON payload to `POLLINATIONS_API_URL`.
2. Uses `async with client.stream("POST", ...)` in `httpx`.
3. Iterates over `response.aiter_lines()`, parses `data: {...}` lines (skipping `data: [DONE]`), and `yield`s each `delta["content"]` chunk.

### Step 2: Service (`modules/chat/chat_service.py`)
Add `stream_completion(payload)`:
1. Creates/loads the `ChatSession`, saves the `user` message, and loads `history` (same as `create_completion`).
2. Returns an `async def event_generator()` that:
   - First yields a metadata event (e.g. `session_id`) so the frontend knows which session was created.
   - Loops over `async for chunk in self.provider.generate_stream(...)`, appends each chunk to `full_reply`, and yields `data: <json>\n\n`.
   - After the stream finishes, saves `"".join(full_reply)` as the `assistant` `ChatMessage` in PostgreSQL and yields `data: [DONE]\n\n`.

### Step 3: Controller (`modules/chat/chat_controller.py`)
Add `POST /api/v1/chat/completions/stream` returning:
```python
from fastapi.responses import StreamingResponse

return StreamingResponse(event_generator(), media_type="text/event-stream")
```

### Step 4: Frontend (`templates/chat.html`)
Use `fetch("/api/v1/chat/completions/stream", ...)` with `response.body.getReader()` + `TextDecoder` to read `data: ...` chunks as they arrive and re-render the assistant's Markdown bubble in real time.
