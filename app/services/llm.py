import httpx
from typing import Optional

from app.core.config import settings
from app.core.logging import logger


class LLMServiceError(RuntimeError):
    pass


class LLMService:
    """Simple, reusable LLM service for HTTP-based providers (Ollama).

    Keeps call-site logic minimal so multiple agents can share the same
    integration. Raises :class:`LLMServiceError` on failures.
    """

    def __init__(self, provider: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None) -> None:
        self.provider = provider or settings.llm_provider
        self.base_url = base_url or settings.llm_base_url
        self.model = model or settings.llm_model

    def _parse_response(self, data: dict) -> str:
        # Ollama returns {'message': {'content': '...'}} in our tests.
        if isinstance(data, dict):
            if "message" in data and isinstance(data["message"], dict):
                content = data["message"].get("content")
                if content:
                    return content

            # Also support common OpenAI-like structures
            choices = data.get("choices")
            if choices and isinstance(choices, list):
                first = choices[0]
                if isinstance(first, dict):
                    msg = first.get("message") or first
                    if isinstance(msg, dict):
                        content = msg.get("content") or msg.get("text")
                        if content:
                            return content
                    else:
                        text = first.get("text")
                        if text:
                            return text

        # If no single text field is found, return the full JSON string so
        # higher-level callers (like PlannerAgent) can parse structured plans.
        try:
            import json as _json

            return _json.dumps(data)
        except Exception:
            raise LLMServiceError("No text content found in LLM response")

    def generate_response(self, message: str, timeout: float = 30.0) -> str:
        if self.provider != "ollama":
            raise LLMServiceError(f"Unsupported LLM provider: {self.provider}")

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": message}],
            "stream": False,
        }

        endpoint = f"{self.base_url.rstrip('/')}/api/chat"

        try:
            resp = httpx.post(endpoint, json=payload, timeout=timeout)
            resp.raise_for_status()
        except httpx.RequestError as exc:
            # Log the underlying exception for diagnostics and re-raise a service error
            logger.exception("LLM request error")
            raise LLMServiceError(f"Request to LLM provider failed: {exc}")
        except httpx.HTTPStatusError as exc:
            logger.exception("LLM provider returned HTTP error")
            raise LLMServiceError(f"LLM provider returned HTTP error: {exc.response.status_code}")

        try:
            data = resp.json()
        except ValueError:
            raise LLMServiceError("Invalid JSON returned from LLM provider")

        # Parse the response and return the assistant text
        return self._parse_response(data).strip()