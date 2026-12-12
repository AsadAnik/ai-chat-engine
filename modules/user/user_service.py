from sqlalchemy.orm import Session
from modules.user.user_models import User
from modules.user.user_schemas import UserCreate, UserLogin
from modules.user.utils.security import hash_password, verify_password, create_access_token
from fastapi import HTTPException

# region FIND BY EMAIL
def find_by_email(email: str, db: Session):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return False
    return user

# FIND BY ID
def find_by_id(id: int, db: Session):
    user = db.query(User).filter(User.id == id).first()
    if not user:
        return False
    return user

# region CREATE USER
def create_user(db: Session, user_info: UserCreate):
    hashed_pw = hash_password(user_info.password)
    new_user = User(
        first_name=user_info.first_name,
        last_name=user_info.last_name,
        email=user_info.email,
        hashed_password=hashed_pw,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# region LOGIN USER
def login_user(db: Session, form_data: UserLogin):
    user = find_by_email(email=form_data.email, db=db)
    if not user or not verify_password(plain_password=form_data.password, hashed_password=user.hashed_password):
        raise HTTPException(
            status_code=400,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    access_token = create_access_token(data={"sub": user.email})
    return access_token