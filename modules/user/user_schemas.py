from typing import Optional

from pydantic import BaseModel, ConfigDict

class UserCreate(BaseModel):
    first_name: str
    last_name: Optional[str] = None
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: Optional[str] = None
    email: str
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class UserLogin(BaseModel):
    email: str
    password: str
