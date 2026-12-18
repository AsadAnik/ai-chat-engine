from fastapi import APIRouter, Depends

from modules.auth.auth_controller import router as auth_router
from modules.auth.utils.security import get_current_user
from modules.chat.chat_controller import router as chat_router
from modules.prompt.prompt_controller import router as prompt_router

api_v1_router = APIRouter()

api_v1_router.include_router(auth_router)
api_v1_router.include_router(prompt_router, dependencies=[Depends(get_current_user)])
api_v1_router.include_router(chat_router, dependencies=[Depends(get_current_user)])
