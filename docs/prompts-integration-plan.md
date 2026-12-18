# Feature Plan: Connecting Saved Prompts (`modules/prompt/`) to AI Chat

This plan explains **why** Saved Prompts exist, **how** they should work with `modules/chat/`, and the steps to connect them.

---

## 1. What Are Saved Prompts For?

Saved Prompts are **predefined, reusable system prompts (AI personas)**—for example:
- *"Senior Python Reviewer"*
- *"SQL Query Expert"*
- *"Concise English Tutor"*

Instead of retyping *"You are a senior software engineer..."* every time you start a chat, you save it once in **Settings** and reuse it across conversations.

---

## 2. How They Work With Chat

- You **do not** need to send the prompt on every single message.
- When starting a **new** `ChatSession` (`session_id: null`), the user picks a saved prompt.
- The backend saves it **once** as the first `ChatMessage` (`role="system"`) in that session.
- Because `ChatService` loads the session's message history on every turn, the AI automatically keeps that persona for the entire conversation.

---

## 3. Implementation Plan

### Step 1: Backend (`modules/chat/`)
1. **`chat_schemas.py`:** Add an optional `prompt_id: Optional[int] = None` field to `ChatCompletionRequest`.
2. **`chat_service.py`:** In `create_completion`, when creating a new `ChatSession`:
   - If `payload.prompt_id` is provided, look up the `Prompt` from the `prompts` table (raising `LookupError` if not found) and use its content as the `role="system"` `ChatMessage`.
   - Otherwise, fall back to `payload.system_prompt` if provided.

### Step 2: Frontend (`templates/chat.html`)
1. Add a **Prompt / Persona** `<select>` dropdown in the chat topbar (default: *"Default (No persona)"*).
2. On page load, fetch `GET /api/v1/prompts/` and populate the dropdown.
3. When sending the first message of a new chat (`currentSessionId === null`), include `prompt_id` in the `POST /api/v1/chat/completions` body.
