from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from modules.prompt.prompt_schemas import PromptCreate, PromptResponse, PromptUpdate
from modules.prompt.prompt_service import (
    create_prompt as create_prompt_svc,
    get_all_prompts as get_all_prompts_svc,
    get_prompt_by_id as get_prompt_by_id_svc,
    update_prompt as update_prompt_svc,
    delete_prompt as delete_prompt_svc,
)

router = APIRouter(prefix="/prompts", tags=["Prompts"])

# region POST /prompts
@router.post("/", response_model=PromptResponse)
def create_prompt(prompt: PromptCreate, db: Session = Depends(get_db)):
    return create_prompt_svc(db=db, prompt=prompt)

# region GET /prompts
@router.get("/", response_model=List[PromptResponse])
def get_all_prompts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_prompts_svc(db=db, skip=skip, limit=limit)

# region PUT /prompts/{prompt_id}
@router.put("/{prompt_id}", response_model=PromptResponse)
def update_prompt(prompt_id: int, updated_prompt: PromptUpdate, db: Session = Depends(get_db)):
    db_prompt = get_prompt_by_id_svc(db, prompt_id)
    if not db_prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return update_prompt_svc(db=db, db_prompt=db_prompt, updated_data=updated_prompt)

# region DELETE /prompts/{prompt_id}
@router.delete("/{prompt_id}")
def delete_prompt(prompt_id: int, db: Session = Depends(get_db)):
    db_prompt = get_prompt_by_id_svc(db, prompt_id)
    if not db_prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")
    delete_prompt_svc(db=db, db_prompt=db_prompt)
    return {"message": "Prompt successfully deleted"}
