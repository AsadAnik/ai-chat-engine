# UI Templates Plan: Login, Register & Dashboard

This document outlines how server-rendered HTML pages are structured and connected to the FastAPI JWT API.

---

## 1. Template Structure

```text
templates/
├── base.html         # Shared layout, dark-mode styling, and container
├── login.html        # Login form -> POST /api/v1/auth/login
├── register.html     # Register form -> POST /api/v1/auth/register
└── dashboard.html    # Protected view: AI settings, services list, and chat UI
```

---

## 2. Routes

| Route | Template | Purpose |
| :--- | :--- | :--- |
| `GET /` & `GET /login` | `login.html` | User sign-in |
| `GET /register` | `register.html` | New user registration |
| `GET /dashboard` | `dashboard.html` | AI Chat + Model/API Key settings + Services list |

---

## 3. Auth Flow

1. **Register (`register.html`):** Sends `first_name`, `last_name`, `email`, and `password` to `POST /api/v1/auth/register`. On success, redirects to `/login`.
2. **Login (`login.html`):** Sends `email` and `password` to `POST /api/v1/auth/login`. Stores the returned `access_token` in `localStorage` and redirects to `/dashboard`.
3. **Dashboard (`dashboard.html`):**
   - Checks `localStorage` for `access_token` on load; redirects to `/login` if missing.
   - Sends `Authorization: Bearer <token>` on authenticated API calls.
   - Includes a Logout button that clears `localStorage` and redirects to `/login`.
