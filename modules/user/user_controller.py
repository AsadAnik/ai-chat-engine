from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from modules.user.user_schemas import Token, UserCreate, UserLogin, UserResponse
from modules.user.user_service import find_by_email, create_user, login_user

router = APIRouter(prefix="/auth", tags=["Auth"])

# region POST /auth/login
@router.post("/login", response_model=Token)
def login_user_endpoint(user_info: UserLogin, db: Session = Depends(get_db)):
    access_token = login_user(db=db, form_data=user_info)
    return Token(access_token=access_token, token_type="bearer")

# region POST /auth/register
@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    find_user = find_by_email(email=user.email, db=db)
    if find_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    new_user = create_user(db=db, user_info=user)
    return new_user
