from typing import Dict, List, Optional
from fastapi import Depends
from sqlalchemy.orm import Session, joinedload
from typing import AsyncGenerator
import json
from core.config import AI_CONTEXT_WINDOW_LIMIT
from core.database import get_db
from modules.chat.chat_models import ChatMessage, ChatSession
from modules.prompt.prompt_models import Prompt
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
    def get_session_detail(self, session_id: int, user_id: Optional[int] = None) -> Optional[ChatSessionDetailResponse]:
        query = self.db.query(ChatSession).options(joinedload(ChatSession.messages)).filter(ChatSession.id == session_id)
        if user_id is not None:
            query = query.filter(ChatSession.user_id == user_id)
        session = query.first()
        if not session:
            return None
        return ChatSessionDetailResponse.model_validate(session)

    # region LIST SESSIONS
    def list_sessions(self, skip: int = 0, limit: int = 50, user_id: Optional[int] = None) -> List[ChatSessionResponse]:
        if user_id is None:
            return []
        sessions = (
            self.db.query(ChatSession)
            .filter(ChatSession.user_id == user_id)
            .order_by(ChatSession.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [ChatSessionResponse.model_validate(s) for s in sessions]

    # region CREATE COMPLETION
    async def create_completion(self, payload: ChatCompletionRequest, user_id: Optional[int] = None) -> ChatCompletionResponse:
        if payload.model not in ALLOWED_MODEL_IDS:
            raise ValueError(f"Unsupported model '{payload.model}'. Choose from: {', '.join(sorted(ALLOWED_MODEL_IDS))}")

        if payload.session_id is not None:
            query = self.db.query(ChatSession).filter(ChatSession.id == payload.session_id)
            if user_id is not None:
                query = query.filter(ChatSession.user_id == user_id)
            session = query.first()
            if not session:
                raise LookupError(f"Chat session {payload.session_id} not found")
        else:
            title = payload.message[:60].strip()
            session = ChatSession(title = title, model = payload.model, user_id = user_id)
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)

            system_content = payload.system_prompt
            if payload.prompt_id is not None:
                prompt_query = self.db.query(Prompt).filter(Prompt.id == payload.prompt_id)

                if user_id is not None:
                    prompt_query = prompt_query.filter(Prompt.user_id == user_id)
                
                saved_prompt = prompt_query.first()
                if not saved_prompt:
                    raise LookupError(f"Prompt {payload.prompt_id} not found")
                
                system_content = saved_prompt.bot_response or saved_prompt.user_input

            if system_content:
                self.db.add(
                    ChatMessage(
                        session_id = session.id,
                        role = "system",
                        content = system_content,
                        model = payload.model,
                    )
                )
                self.db.commit()

        user_msg = ChatMessage(
            session_id = session.id,
            role = "user",
            content = payload.message,
            model = payload.model,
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

        reply_text = await self.provider.generate(messages = messages, model = payload.model)

        assistant_msg = ChatMessage(
            session_id = session.id,
            role = "assistant",
            content = reply_text,
            model = payload.model,
        )
        self.db.add(assistant_msg)
        self.db.commit()
    
        return ChatCompletionResponse(
            session_id = session.id,
            model = payload.model,
            reply = reply_text,
        )

    # region STREAM COMPLETION
    async def stream_completion(self, payload: ChatCompletionRequest, user_id: Optional[int] = None) -> AsyncGenerator[str, None]:
        if payload.model not in ALLOWED_MODEL_IDS:
            raise ValueError(f"Unsupported model '{payload.model}'")
        
        # 1. Load or create session (same as create_completion)
        if payload.session_id is not None:
            query = self.db.query(ChatSession).filter(ChatSession.id == payload.session_id)
            if user_id is not None:
                query = query.filter(ChatSession.user_id == user_id)
            session = query.first()
            if not session:
                raise LookupError(f"Chat session {payload.session_id} not found")
        else:
            session = ChatSession(title = payload.message[:60].strip(), model = payload.model, user_id = user_id)
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
        
        # 2. Save user message & load history
        self.db.add(ChatMessage(session_id = session.id, role = "user", content = payload.message, model = payload.model))
        self.db.commit()

        history = (
            self.db.query(ChatMessage)
            .filter(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.asc())
            .limit(AI_CONTEXT_WINDOW_LIMIT)
            .all()
        )
        messages = [{"role": m.role, "content": m.content} for m in history]

        async def event_generator():
            yield f"data: {json.dumps({'session_id': session.id})}\n\n"
            full_reply = []
            async for token in self.provider.generate_stream(messages = messages, model = payload.model):
                full_reply.append(token)
                yield f"data: {json.dumps({'token': token})}\n\n"
            
            self.db.add(ChatMessage(session_id = session.id, role = "assistant", content = "".join(full_reply), model = payload.model))
            self.db.commit()
            yield "data: [DONE]\n\n"
        
        return event_generator()


    # region DELETE SESSION
    def delete_session_by_id(self, session_id: int, user_id: Optional[int] = None) -> bool:
        query = self.db.query(ChatSession).filter(ChatSession.id == session_id)
        if user_id is not None:
            query = query.filter(ChatSession.user_id == user_id)

        session = query.first()
        if not session:
            return False
            
        self.db.delete(session)
        self.db.commit()
        return True

# Dependency Factory - that FastAPI calls on each request
def get_chat_service(db: Session = Depends(get_db)) -> ChatService:
    return ChatService(db = db)
