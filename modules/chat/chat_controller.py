from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request
import httpx
import json
from fastapi.responses import StreamingResponse
from core.limiter import limiter
from core.config import RATE_LIMIT_CHAT_COMPLETION
from modules.chat.chat_schemas import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatSessionDetailResponse,
    ChatSessionResponse,
    ModelInfo,
)
from modules.chat.chat_service import ChatService, get_chat_service
from modules.auth.auth_models import User
from modules.auth.utils.security import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])


# region GET /models
@router.get("/models", response_model=List[ModelInfo])
def get_available_models(service: ChatService = Depends(get_chat_service)):
    return service.list_models()


# region POST /completions
@router.post("/completions", response_model=ChatCompletionResponse)
@limiter.limit(RATE_LIMIT_CHAT_COMPLETION)
async def create_chat_completion(
    request: Request,
    payload: ChatCompletionRequest,
    service: ChatService = Depends(get_chat_service),
    current_user: User = Depends(get_current_user),
):
    try:
        return await service.create_completion(payload=payload, user_id=current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"LLM provider error: {exc}")


# region POST /completions/stream
@router.post("/completions/stream")
@limiter.limit(RATE_LIMIT_CHAT_COMPLETION)
async def stream_chat_completion(
    request: Request,
    payload: ChatCompletionRequest,
    service: ChatService = Depends(get_chat_service),
    current_user: User = Depends(get_current_user),
):
    try:
        generator = await service.stream_completion(payload=payload, user_id=current_user.id)
        return StreamingResponse(generator, media_type="text/event-stream")

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"LLM provider error: {exc}")


# region GET /sessions
@router.get("/sessions", response_model=List[ChatSessionResponse])
def get_chat_sessions(
    request: Request, 
    skip: int = 0, 
    limit: int = 50, 
    service: ChatService = Depends(get_chat_service), 
    current_user: User = Depends(get_current_user)
):
    return service.list_sessions(skip = skip, limit = limit, user_id = current_user.id)


# region GET /sessions/{session_id}
@router.get("/sessions/{session_id}", response_model=ChatSessionDetailResponse)
def get_chat_session_detail(
    session_id: int,
    service: ChatService = Depends(get_chat_service),
    current_user: User = Depends(get_current_user),
):
    session = service.get_session_detail(session_id=session_id, user_id=current_user.id)
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    return session


# region DELETE /sessions/{session_id}
@router.delete("/sessions/{session_id}")
def delete_chat_session(
    session_id: int,
    service: ChatService = Depends(get_chat_service),
    current_user: User = Depends(get_current_user),
):
    if not service.delete_session_by_id(session_id=session_id, user_id=current_user.id):
        raise HTTPException(status_code=404, detail="Chat session not found")
    return {"message": "Chat session deleted"}
