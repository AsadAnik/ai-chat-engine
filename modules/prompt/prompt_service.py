from sqlalchemy.orm import Session
from modules.prompt.prompt_models import Prompt
from modules.prompt.prompt_schemas import PromptCreate, PromptUpdate

# region CREATE PROMPT
def create_prompt(db: Session, prompt: PromptCreate):
    new_prompt = Prompt(user_input=prompt.user_input, bot_response=prompt.bot_response)
    db.add(new_prompt)
    db.commit()
    db.refresh(new_prompt)
    return new_prompt

# region GET ALL PROMPTS
def get_all_prompts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Prompt).offset(skip).limit(limit).all()

# region GET PROMPT BY ID
def get_prompt_by_id(db: Session, prompt_id: int):
    return db.query(Prompt).filter(Prompt.id == prompt_id).first()

# region UPDATE PROMPT
def update_prompt(db: Session, db_prompt: Prompt, updated_data: PromptUpdate):
    db_prompt.user_input = updated_data.user_input
    db_prompt.bot_response = updated_data.bot_response
    db.commit()
    db.refresh(db_prompt)
    return db_prompt

# region DELETE PROMPT
def delete_prompt(db: Session, db_prompt: Prompt):
    db.delete(db_prompt)
    db.commit()
    return True
