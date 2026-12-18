from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from modules.auth.auth_models import User
from modules.auth.auth_schemas import UserCreate, UserLogin
from modules.auth.utils.security import create_access_token, hash_password, verify_password


class AuthService:
    """Service layer for user registration, lookup, and JWT login."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # region FIND BY EMAIL
    def find_by_email(self, email: str):
        user = self.db.query(User).filter(User.email == email).first()
        return user if user else False

    # region FIND BY ID
    def find_by_id(self, user_id: int):
        user = self.db.query(User).filter(User.id == user_id).first()
        return user if user else False

    # region CREATE USER
    def create_user(self, user_info: UserCreate):
        hashed_pw = hash_password(user_info.password)
        new_user = User(
            first_name=user_info.first_name,
            last_name=user_info.last_name,
            email=user_info.email,
            hashed_password=hashed_pw,
        )
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        return new_user

    # region LOGIN USER
    def login_user(self, form_data: UserLogin):
        user = self.find_by_email(email=form_data.email)
        if not user or not verify_password(plain_password=form_data.password, hashed_password=user.hashed_password):
            raise HTTPException(
                status_code=400,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return create_access_token(data={"sub": user.email})


# Dependency Factory - that FastAPI calls on each request
def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db=db)
