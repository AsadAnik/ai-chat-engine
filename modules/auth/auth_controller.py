from fastapi import APIRouter, Depends, HTTPException

from modules.auth.auth_schemas import Token, UserCreate, UserLogin, UserResponse
from modules.auth.auth_service import AuthService, get_auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


# region POST /auth/login
@router.post("/login", response_model=Token)
def login_user_endpoint(user_info: UserLogin, service: AuthService = Depends(get_auth_service)):
    access_token = service.login_user(form_data=user_info)
    return Token(access_token=access_token, token_type="bearer")


# region POST /auth/register
@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, service: AuthService = Depends(get_auth_service)):
    if service.find_by_email(email=user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    return service.create_user(user_info=user)
