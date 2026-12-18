# Rate Limiting Guide (`slowapi`)

This guide explains **why** rate limiting matters in real-world backends (especially AI APIs), **how** we implemented it in `ai-chat-engine`, and **how** to configure or customize it.

---

## 1. Why Do We Need Rate Limiting?

Without rate limiting, any client (or bot) can send thousands of requests per second to your API. In production, that causes three big problems:

1. **Protecting AI Costs & Upstream Quotas:** Every call to `/api/v1/chat/completions` hits an external LLM provider (Pollinations.ai). A single buggy frontend loop or script could burn through your quota or rack up unexpected bills in seconds.
2. **Stopping Brute-Force Attacks:** On `/api/v1/auth/login`, rate limiting blocks attackers from guessing thousands of passwords per minute.
3. **Keeping the Server Healthy:** It prevents one abusive client from exhausting your CPU and PostgreSQL connection pool so other users still get fast responses.

---

## 2. Our Implementation & Motivation

We used **`slowapi`** (the standard FastAPI rate-limiting library, similar to `@nestjs/throttler` in NestJS) with a **global middleware** approach so every endpoint is protected by default:

1. **Environment-driven config (`.env.dev` & `core/config.py`):**
   - `RATE_LIMIT=60/minute` is loaded via `_env("RATE_LIMIT", "60/minute")` so you can tune limits per environment without changing code.
2. **Shared limiter (`core/limiter.py`):**
   ```python
   from slowapi import Limiter
   from slowapi.util import get_remote_address
   from core.config import RATE_LIMIT

   limiter = Limiter(key_func=get_remote_address, default_limits=[RATE_LIMIT])
   ```
   - `get_remote_address` tracks requests per client IP address.
3. **Global middleware (`main.py`):**
   - `app.state.limiter = limiter`
   - `app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)`
   - `app.add_middleware(SlowAPIMiddleware)`

---

## 3. What Happens When a User Hits the Limit?

- With `60/minute`, a client IP can make up to **60 requests in a 60-second window**.
- Normal chatting or browsing won't hit this limit.
- If exceeded, FastAPI automatically returns **`429 Too Many Requests`** with a `Retry-After` header until the window resets.

### Optional: Stricter Per-Route Limits
You can override the global default on expensive routes (e.g., AI completions) by adding `request: Request` and `@limiter.limit("10/minute")`:

```python
@router.post("/completions", response_model=ChatCompletionResponse)
@limiter.limit("10/minute")
async def create_chat_completion(request: Request, payload: ChatCompletionRequest, ...):
    ...
```
