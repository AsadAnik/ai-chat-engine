# Fix Plan: `get_current_user` Auth Flow

This plan covers a focused bug fix for JWT-protected routes in `ai-chat-engine`.

---

## 1. Why This Fix Matters

Protected API routes (`/api/v1/prompts/*`, `/api/v1/chat/*`) rely on `get_current_user` as a FastAPI dependency in `modules/api_router.py`:

```python
api_v1_router.include_router(prompt_router, dependencies=[Depends(get_current_user)])
api_v1_router.include_router(chat_router, dependencies=[Depends(get_current_user)])
```

If `get_current_user` does not correctly validate the token and return the authenticated user, the API either blocks valid users or fails to resolve the current user identity.

---

## 2. Current Problem (Code Trace)

File: `modules/auth/utils/security.py`

Current behavior:

1. Reads the bearer token from `HTTPAuthorizationCredentials`.
2. Decodes the JWT and extracts `email` from `payload["sub"]`.
3. If the token is invalid/expired, it correctly raises `401 Invalid or expired token.`
4. **Bug:** the user lookup + `return user` code is indented inside the `except` block, *after* a `raise`.
   - That code is unreachable.
   - On a valid token, the function decodes successfully, exits the `try`, skips the `except`, and then reaches the end of the function with **no return**.
   - Result: valid requests are not rejected, but `get_current_user` returns `None` instead of a `User`.

Why this is bad:
- Auth protection is incomplete (identity is not actually resolved).
- The intended "user not found" check never runs.
- Future endpoints that need `current_user` (for user-owned chat sessions, etc.) cannot trust this dependency.

---

## 3. Proposed Fix (Minimal, Local)

Update only `modules/auth/utils/security.py` (`get_current_user`).

### Target behavior

1. Decode the JWT inside `try/except jwt.PyJWTError`.
2. Read `email = payload.get("sub")`.
3. If decode fails -> `401 Invalid or expired token.`
4. If `email` is missing -> `401 Invalid token.`
5. Query `users` by email.
6. If no user -> `401 User not found.`
7. Return the `User` ORM object.

### Suggested shape

```python
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_schema),
    db: Session = Depends(get_db),
):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
        email = payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )

    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token.",
        )

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found.",
        )

    return user
```

Notes:
- Keep the fix inside this function (no unrelated refactors).
- Keep using `bcrypt`/`PyJWT` directly (project rule).
- Avoid Python 3.10-only type syntax like `str | None` unless the project version is bumped; `payload.get("sub")` is enough here.

---

## 4. Files to Change

| File | Change |
| :--- | :--- |
| `modules/auth/utils/security.py` | Fix control flow in `get_current_user` so valid tokens resolve and return a `User`. |

No DB migration, no router changes, no schema changes.

---

## 5. Manual Verification (After Applying the Fix)

Start services (if needed):

```bash
uv run task docker-up
uv run task migrate-up
uv run task dev
```

### A. Register (if needed)

```bash
curl -X POST http://localhost:8080/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Test","last_name":"User","email":"test@example.com","password":"secret123"}'
```

### B. Login and copy `access_token`

```bash
curl -X POST http://localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"secret123"}'
```

### C. Valid token should work (200)

```bash
curl http://localhost:8080/api/v1/prompts/ \
  -H "Authorization: Bearer <access_token>"
```

Also test a chat endpoint:

```bash
curl http://localhost:8080/api/v1/chat/models \
  -H "Authorization: Bearer <access_token>"
```

### D. Invalid token should fail (401)

```bash
curl -i http://localhost:8080/api/v1/prompts/ \
  -H "Authorization: Bearer invalid.token.value"
```

### E. Missing token should fail (401/403 from HTTPBearer)

```bash
curl -i http://localhost:8080/api/v1/prompts/
```

Expected outcome:
- Valid token -> request passes auth and endpoint returns a normal response.
- Invalid/expired/missing token -> request is rejected.
- Token for a deleted/non-existent user -> `401 User not found.`

---

## 6. Risks / Edge Cases

- **`sub` claim type:** login currently stores email as `sub`, so lookup by email is correct.
- **User deleted after token issued:** returning `401 User not found` is the right safe behavior.
- **No behavior change for login/register:** this fix only affects the authenticated dependency flow.
- **Protected routes currently ignore the returned user:** that is okay; returning the user is still correct and enables future user-scoped features.

---

## 7. Follow-up (Out of Scope for This Fix)

These are related but should be handled separately:

1. **Scope chat sessions/messages to the authenticated user** (`ChatService` currently does not set/filter `chat_sessions.user_id`).
2. **Add `current_user` parameter to endpoints/services that need ownership checks** (e.g., session detail/delete).
3. **Small config cleanup:** duplicate `POLLINATIONS_API_KEY` assignment and `AI_CONTEXT_WINDOW_LIMIT` type handling in `core/config.py`.
4. **Apply the same rate-limit pattern to `/chat/completions/stream`** if desired.

Keep this fix focused so auth behavior is correct before adding ownership logic.
