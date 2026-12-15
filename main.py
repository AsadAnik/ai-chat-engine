from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn
from core.config import HOST, PORT, RELOAD
from modules.user.user_controller import router as user_router
from modules.prompt.prompt_controller import router as prompt_router
from modules.chat.chat_controller import router as chat_router

app = FastAPI()
templates = Jinja2Templates(directory="templates")

app.include_router(user_router, prefix="/api/v1")
app.include_router(prompt_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")

@app.get("/", response_class=HTMLResponse)
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard.html")

@app.get("/settings", response_class=HTMLResponse)
def settings_page(request: Request):
    return templates.TemplateResponse(request=request, name="settings.html")

if __name__ == "__main__":
    uvicorn.run("main:app", host=HOST, port=PORT, reload=RELOAD)
