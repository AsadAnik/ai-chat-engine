from typing import Optional

from pydantic import BaseModel, ConfigDict

class PromptCreate(BaseModel):
    user_input: str
    bot_response: str

class PromptResponse(BaseModel):
    id: int
    user_input: str
    bot_response: str
    model_config = ConfigDict(from_attributes=True)

class PromptUpdate(BaseModel):
    user_input: str
    bot_response: str
