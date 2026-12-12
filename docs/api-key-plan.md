# Implementation Plan: API Key Generation & Access Control

This document outlines how `ai-chat-engine` generates, stores, and verifies API keys for external connections.

---

## 1. Authentication Model

`ai-chat-engine` uses two complementary authentication mechanisms:

| Mechanism | Header | Used By | Purpose |
| :--- | :--- | :--- | :--- |
| **JWT** | `Authorization: Bearer <jwt>` | Web UI (`/dashboard`, `/settings`) | User login session, managing API keys & settings |
| **API Key** | `X-API-Key: ace_<token>` | External apps & integrations | Authenticating requests to `POST /api/v1/ai-chat/` |

**Security Principle:** Raw API keys are **never** stored in the database. A key is generated once, shown to the user once, and only its **SHA-256 hash** is persisted in PostgreSQL.

---

## 2. Database Schema (`api_keys` table)

Module location: `modules/api_key/api_key_models.py`

| Column | Type | Notes |
| :--- | :--- | :--- |
| `id` | `Integer` | Primary key |
| `user_id` | `Integer` | Foreign key → `users.id` |
| `name` | `String` | Human-readable label (e.g., `"Portfolio Bot"`) |
| `key_prefix` | `String` | First 10 chars (e.g., `"ace_9f2a1b"`) for UI display |
| `hashed_key` | `String` | Unique, indexed SHA-256 hash of the full key |
| `is_active` | `Boolean` | Default `True`; set to `False` when revoked |
| `created_at` | `DateTime` | Creation timestamp (UTC) |
| `last_used_at` | `DateTime` | Nullable; updated on each valid API request |

---

## 3. Module Structure (`modules/api_key/`)

```text
modules/api_key/
├── __init__.py
├── api_key_models.py       # ApiKey SQLAlchemy model
├── api_key_schemas.py      # ApiKeyCreate, ApiKeyCreateResponse (includes raw_key), ApiKeyResponse
├── api_key_service.py      # Key generation, SHA-256 hashing, listing, revocation, verification
└── api_key_controller.py   # REST endpoints under /api/v1/api-keys
```

---

## 4. Endpoints (`modules/api_key/api_key_controller.py`)

1. **`POST /api/v1/api-keys/`** *(JWT-protected)*
   - Generates a random key using `secrets.token_urlsafe(32)` prefixed with `ace_`.
   - Stores `hashed_key` (SHA-256) and `key_prefix` in PostgreSQL.
   - Returns the raw key **once** in `ApiKeyCreateResponse`.
2. **`GET /api/v1/api-keys/`** *(JWT-protected)*
   - Lists all API keys belonging to the logged-in user (`id`, `name`, `key_prefix`, `is_active`, `created_at`, `last_used_at`).
3. **`DELETE /api/v1/api-keys/{key_id}`** *(JWT-protected)*
   - Revokes a key (`is_active = False`) if it belongs to the logged-in user.

---

## 5. Protecting AI Endpoints (`verify_api_key` dependency)

- Read `X-API-Key` from request headers.
- Hash the incoming key with SHA-256 and query `api_keys` where `hashed_key == <hash>` and `is_active == True`.
- If missing or invalid → raise `401 Unauthorized`.
- Update `last_used_at` and return the owning `User`.
- Attach `Depends(verify_api_key)` to `POST /api/v1/ai-chat/`.

---

## 6. UI Integration

- Add an **API Keys** section in `templates/settings.html` (or a dedicated `/api-keys` page in the sidebar) allowing users to:
  - Create a named API key and copy it once.
  - View existing keys by prefix and last-used timestamp.
  - Revoke keys.
