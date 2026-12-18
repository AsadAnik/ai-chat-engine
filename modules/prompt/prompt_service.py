from fastapi import Depends
from sqlalchemy.orm import Session

from core.database import get_db
from modules.prompt.prompt_models import Prompt
from modules.prompt.prompt_schemas import PromptCreate, PromptUpdate


class PromptService:
    """Service layer for prompt CRUD operations."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_prompt(self, prompt: PromptCreate):
        new_prompt = Prompt(user_input=prompt.user_input, bot_response=prompt.bot_response)
        self.db.add(new_prompt)
        self.db.commit()
        self.db.refresh(new_prompt)
        return new_prompt

    def get_all_prompts(self, skip: int = 0, limit: int = 100):
        return self.db.query(Prompt).offset(skip).limit(limit).all()

    def get_prompt_by_id(self, prompt_id: int):
        return self.db.query(Prompt).filter(Prompt.id == prompt_id).first()

    def update_prompt(self, db_prompt: Prompt, updated_data: PromptUpdate):
        db_prompt.user_input = updated_data.user_input
        db_prompt.bot_response = updated_data.bot_response
        self.db.commit()
        self.db.refresh(db_prompt)
        return db_prompt

    def delete_prompt(self, db_prompt: Prompt):
        self.db.delete(db_prompt)
        self.db.commit()
        return True


def get_prompt_service(db: Session = Depends(get_db)) -> PromptService:
    return PromptService(db=db)
