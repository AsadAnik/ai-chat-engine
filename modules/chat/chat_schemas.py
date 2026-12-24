from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ModelInfo(BaseModel):
    id: str
    name: str
    provider: str


class ChatCompletionRequest(BaseModel):
    model: str = Field(default="openai-fast", description="Model ID to use (e.g., openai, mistral, llama, deepseek, gemini)")
    message: str = Field(..., min_length=1, description="User prompt message")
    session_id: Optional[int] = Field(default=None, description="Existing chat session ID, or null to start a new session")
    prompt_id: Optional[int] = Field(default=None, description="Optional saved prompt ID for a new session")
    system_prompt: Optional[str] = Field(default=None, description="Optional system instruction for a new session")


class ChatCompletionResponse(BaseModel):
    session_id: int
    model: str
    reply: str


class ChatMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    model: str
    created_at: datetime


class ChatSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: Optional[str] = None
    model: str
    created_at: datetime


class ChatSessionDetailResponse(ChatSessionResponse):
    messages: List[ChatMessageResponse] = []
