from typing import Protocol

import httpx


class LLMConnectionError(RuntimeError):
    """Raised when the backend cannot reach the configured language model."""


class LanguageModelClient(Protocol):
    async def ask(self, prompt: str) -> str:
        """Return a generated answer."""


class OllamaHttpClient:
    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def ask(self, prompt: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": self.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "stream": False,
                    },
                )
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMConnectionError(
                f"Could not reach Ollama at {self.base_url}. "
                "Make sure Ollama is installed, running, and the configured model is available."
            ) from exc
        payload = response.json()
        return payload["message"]["content"]


class StubLanguageModelClient:
    async def ask(self, prompt: str) -> str:
        return f"Stub answer based on prompt: {prompt[:120]}"
