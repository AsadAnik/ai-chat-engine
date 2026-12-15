from typing import Dict, List
import httpx

from core.config import POLLINATIONS_API_KEY, POLLINATIONS_CHAT_API_URL
from modules.chat.providers.base import BaseLLMProvider

AVAILABLE_MODELS: List[Dict[str, str]] = [
    {"id": "openai/gpt-5.4-nano", "name": "OpenAI GPT-5.4 Nano", "provider": "pollinations"},
    {"id": "openai/gpt-5.4-mini", "name": "OpenAI GPT-5.4 Mini", "provider": "pollinations"},
    {"id": "google/gemini-2.5-flash-lite", "name": "Google Gemini 2.5 Flash Lite", "provider": "pollinations"},
    {"id": "mistralai/mistral-small-4", "name": "Mistral Small 4", "provider": "pollinations"},
    {"id": "deepseek/deepseek-v4.1-flash-1017", "name": "DeepSeek V4.1 Flash", "provider": "pollinations"},
]


class PollinationsProvider(BaseLLMProvider):
    """OpenAI-compatible LLM provider backed by Pollinations.ai."""

    def __init__(self, timeout: float = 60.0) -> None:
        self.timeout = timeout

    async def generate(self, messages: List[Dict[str, str]], model: str) -> str:
        if not POLLINATIONS_API_KEY:
            raise ValueError("POLLINATIONS_API_KEY is not set in environment")

        headers = {
            "Authorization": f"Bearer {POLLINATIONS_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": messages,
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(POLLINATIONS_CHAT_API_URL, headers=headers, json=payload)
            if response.is_error:
                raise ValueError(f"Pollinations {response.status_code}: {response.text}")
            data = response.json()

        choices = data.get("choices") or []
        if not choices:
            raise ValueError("Pollinations API returned no choices")

        content = choices[0].get("message", {}).get("content")
        if not content:
            raise ValueError("Pollinations API returned an empty message")
        return content
