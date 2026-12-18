import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
APP_ENV = os.getenv("APP_ENV", "dev").lower()

ENV_FILE = BASE_DIR / f".env.{APP_ENV}"
if ENV_FILE.exists():
    load_dotenv(dotenv_path=ENV_FILE)
else:
    load_dotenv(dotenv_path=BASE_DIR / ".env")


def _env(name: str, default: Optional[str] = None) -> Optional[str]:
    value = os.getenv(name)
    return value if value not in (None, "") else default


DATABASE_URL = _env("DATABASE_URL")
SECRET_KEY = _env("SECRET_KEY")
JWT_ALGORITHM = _env("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(_env("ACCESS_TOKEN_EXPIRE_MINUTES", "60") or "60")

HOST = _env("HOST", "localhost")
PORT = int(_env("PORT", "8080") or "8080")
RELOAD = (_env("RELOAD", "true" if APP_ENV == "dev" else "false") or "false").lower() == "true"

POLLINATIONS_API_KEY = _env("POLLINATIONS_API_KEY")

POLLINATIONS_CHAT_API_URL = _env("POLLINATIONS_CHAT_API_URL")
POLLINATIONS_API_KEY = _env("POLLINATIONS_API_KEY")

AI_CONTEXT_WINDOW_LIMIT = _env("AI_CONTEXT_WINDOW_LIMIT")

RATE_LIMIT = _env("RATE_LIMIT", "60/minute")
RATE_LIMIT_CHAT_COMPLETION = _env("RATE_LIMIT_CHAT_COMPLETION", "10/minute")