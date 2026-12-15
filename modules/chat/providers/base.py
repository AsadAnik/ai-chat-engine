from abc import ABC, abstractmethod
from typing import Dict, List


class BaseLLMProvider(ABC):
    """Abstract base class for LLM chat providers."""

    @abstractmethod
    async def generate(self, messages: List[Dict[str, str]], model: str) -> str:
        """Send chat messages to the provider and return the assistant reply."""
        raise NotImplementedError
