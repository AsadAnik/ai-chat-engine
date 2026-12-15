from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from modules.chat.chat_models import ChatMessage, ChatSession
from modules.chat.chat_schemas import ChatCompletionRequest, ChatCompletionResponse
from modules.chat.providers.base import BaseLLMProvider
from modules.chat.providers.pollinations import AVAILABLE_MODELS, PollinationsProvider

ALLOWED_MODEL_IDS = {m["id"] for m in AVAILABLE_MODELS}
CONTEXT_WINDOW_LIMIT = 20

# region LIST MODELS
def list_models() -> List[Dict[str, str]]:
    return AVAILABLE_MODELS

# region GET SESSION
def get_session(db: Session, session_id: int) -> Optional[ChatSession]:
    return db.query(ChatSession).filter(ChatSession.id == session_id).first()


# region LIST SESSIONS
def list_sessions(db: Session, skip: int = 0, limit: int = 50) -> List[ChatSession]:
    return (
        db.query(ChatSession)
        .order_by(ChatSession.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

# region CREATE COMPLETION
async def create_completion(db: Session, payload: ChatCompletionRequest, provider: Optional[BaseLLMProvider] = None) -> ChatCompletionResponse:
    if payload.model not in ALLOWED_MODEL_IDS:
        raise ValueError(f"Unsupported model '{payload.model}'. Choose from: {', '.join(sorted(ALLOWED_MODEL_IDS))}")

    llm = provider or PollinationsProvider()

    if payload.session_id is not None:
        session = get_session(db, payload.session_id)
        if not session:
            raise LookupError(f"Chat session {payload.session_id} not found")
    else:
        title = payload.message[:60].strip()
        session = ChatSession(title=title, model=payload.model)
        db.add(session)
        db.commit()
        db.refresh(session)

        if payload.system_prompt:
            db.add(
                ChatMessage(
                    session_id=session.id,
                    role="system",
                    content=payload.system_prompt,
                    model=payload.model,
                )
            )
            db.commit()

    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=payload.message,
        model=payload.model,
    )
    db.add(user_msg)
    db.commit()

    history = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .limit(CONTEXT_WINDOW_LIMIT)
        .all()
    )
    messages = [{"role": msg.role, "content": msg.content} for msg in history]

    reply_text = await llm.generate(messages=messages, model=payload.model)

    assistant_msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=reply_text,
        model=payload.model,
    )
    db.add(assistant_msg)
    db.commit()

    return ChatCompletionResponse(
        session_id=session.id,
        model=payload.model,
        reply=reply_text,
    )
