from typing import List
from fastapi import APIRouter, Depends, HTTPException
import httpx
from sqlalchemy.orm import Session

from core.database import get_db
from modules.chat.chat_schemas import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatSessionDetailResponse,
    ChatSessionResponse,
    ModelInfo,
)
from modules.chat.chat_service import (
    create_completion as create_completion_svc,
    get_session as get_session_svc,
    list_models as list_models_svc,
    list_sessions as list_sessions_svc,
)

router = APIRouter(prefix="/chat", tags=["Chat"])

# region GET /models
@router.get("/models", response_model=List[ModelInfo])
def get_available_models():
    return list_models_svc()

# region POST /completions
@router.post("/completions", response_model=ChatCompletionResponse)
async def create_chat_completion(
    payload: ChatCompletionRequest,
    db: Session = Depends(get_db),
):
    try:
        return await create_completion_svc(db=db, payload=payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"LLM provider error: {exc}")

# region GET /sessions
@router.get("/sessions", response_model=List[ChatSessionResponse])
def get_chat_sessions(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return list_sessions_svc(db=db, skip=skip, limit=limit)

# region GET /sessions/{session_id}
@router.get("/sessions/{session_id}", response_model=ChatSessionDetailResponse)
def get_chat_session_detail(session_id: int, db: Session = Depends(get_db)):
    session = get_session_svc(db=db, session_id=session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    return session
