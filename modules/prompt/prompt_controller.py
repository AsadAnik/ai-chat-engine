from typing import List
from fastapi import APIRouter, Depends, HTTPException

from modules.prompt.prompt_schemas import PromptCreate, PromptResponse, PromptUpdate
from modules.prompt.prompt_service import PromptService, get_prompt_service
from modules.auth.auth_models import User
from modules.auth.utils.security import get_current_user

router = APIRouter(prefix="/prompts", tags=["Prompts"])


# region POST /prompts
@router.post("/", response_model=PromptResponse)
def create_prompt(
    prompt: PromptCreate,
    service: PromptService = Depends(get_prompt_service),
    current_user: User = Depends(get_current_user)
):
    return service.create_prompt(prompt = prompt, user_id = current_user.id)


# region GET /prompts
@router.get("/", response_model=List[PromptResponse])
def get_all_prompts(skip: int = 0, limit: int = 100, service: PromptService = Depends(get_prompt_service), current_user: User = Depends(get_current_user)):
    return service.get_all_prompts(skip = skip, limit = limit, user_id = current_user.id)


# region PUT /prompts/{prompt_id}
@router.put("/{prompt_id}", response_model=PromptResponse)
def update_prompt(prompt_id: int, updated_prompt: PromptUpdate, service: PromptService = Depends(get_prompt_service), current_user: User = Depends(get_current_user)):
    db_prompt = service.get_prompt_by_id(prompt_id = prompt_id, user_id = current_user.id)
    if not db_prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")

    return service.update_prompt(db_prompt = db_prompt, updated_data = updated_prompt)


# region DELETE /prompts/{prompt_id}
@router.delete("/{prompt_id}")
def delete_prompt(prompt_id: int, service: PromptService = Depends(get_prompt_service), current_user: User = Depends(get_current_user)):
    db_prompt = service.get_prompt_by_id(prompt_id = prompt_id, user_id = current_user.id)
    if not db_prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")

    return service.delete_prompt(db_prompt = db_prompt)
