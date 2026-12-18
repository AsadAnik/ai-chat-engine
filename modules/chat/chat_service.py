from typing import Dict, List, Optional
from fastapi import Depends
from sqlalchemy.orm import Session, joinedload

from core.config import AI_CONTEXT_WINDOW_LIMIT
from core.database import get_db
from modules.chat.chat_models import ChatMessage, ChatSession
from modules.chat.chat_schemas import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatSessionDetailResponse,
    ChatSessionResponse,
)
from modules.chat.providers.base import BaseLLMProvider
from modules.chat.providers.pollinations import AVAILABLE_MODELS, PollinationsProvider

ALLOWED_MODEL_IDS = {m["id"] for m in AVAILABLE_MODELS}

class ChatService:
    """Service layer for AI chat sessions, messages, and LLM completions."""

    def __init__(self, db: Session, provider: Optional[BaseLLMProvider] = None) -> None:
        self.db = db
        self.provider = provider or PollinationsProvider()

    # region LIST MODELS
    def list_models(self) -> List[Dict[str, str]]:
        return AVAILABLE_MODELS

    # region SESSION DETAILS
    def get_session_detail(self, session_id: int) -> Optional[ChatSessionDetailResponse]:
        session = (
            self.db.query(ChatSession)
            .options(joinedload(ChatSession.messages))
            .filter(ChatSession.id == session_id)
            .first()
        )
        if not session:
            return None
        return ChatSessionDetailResponse.model_validate(session)

    # region LIST SESSIONS
    def list_sessions(self, skip: int = 0, limit: int = 50) -> List[ChatSessionResponse]:
        sessions = (
            self.db.query(ChatSession)
            .order_by(ChatSession.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [ChatSessionResponse.model_validate(s) for s in sessions]

    # region DELETE SESSION
    def delete_session_by_id(self, session_id: int) -> bool:
        session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            return False
        self.db.delete(session)
        self.db.commit()
        return True

    # region CREATE COMPLETION
    async def create_completion(self, payload: ChatCompletionRequest) -> ChatCompletionResponse:
        if payload.model not in ALLOWED_MODEL_IDS:
            raise ValueError(
                f"Unsupported model '{payload.model}'. Choose from: {', '.join(sorted(ALLOWED_MODEL_IDS))}"
            )

        if payload.session_id is not None:
            session = self.db.query(ChatSession).filter(ChatSession.id == payload.session_id).first()
            if not session:
                raise LookupError(f"Chat session {payload.session_id} not found")
        else:
            title = payload.message[:60].strip()
            session = ChatSession(title=title, model=payload.model)
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)

            if payload.system_prompt:
                self.db.add(
                    ChatMessage(
                        session_id=session.id,
                        role="system",
                        content=payload.system_prompt,
                        model=payload.model,
                    )
                )
                self.db.commit()

        user_msg = ChatMessage(
            session_id=session.id,
            role="user",
            content=payload.message,
            model=payload.model,
        )
        self.db.add(user_msg)
        self.db.commit()

        history = (
            self.db.query(ChatMessage)
            .filter(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.asc())
            .limit(AI_CONTEXT_WINDOW_LIMIT)
            .all()
        )
        messages = [{"role": msg.role, "content": msg.content} for msg in history]

        reply_text = await self.provider.generate(messages=messages, model=payload.model)

        assistant_msg = ChatMessage(
            session_id=session.id,
            role="assistant",
            content=reply_text,
            model=payload.model,
        )
        self.db.add(assistant_msg)
        self.db.commit()
    
        return ChatCompletionResponse(
            session_id=session.id,
            model=payload.model,
            reply=reply_text,
        )

# Dependency Factory - that FastAPI calls on each request
def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    return ChatService(db=db)
