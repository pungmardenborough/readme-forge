from __future__ import annotations

from typing import Any

from readme_forge.domain.exceptions import ProviderError, ProviderNotAvailableError
from readme_forge.domain.interfaces import LLMProvider
from readme_forge.utils.logging import get_logger

logger = get_logger("llm")


class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str) -> None:
        super().__init__(api_key)
        self._client: Any = None

    @property
    def name(self) -> str:
        return "gemini"

    def _get_client(self) -> Any:
        if self._client is None:
            try:
                from google import genai
                self._client = genai.Client(api_key=self._api_key)
            except ImportError as e:
                raise ProviderNotAvailableError(
                    "Gemini SDK not installed. Install with: pip install google-genai"
                ) from e
        return self._client

    def generate(self, prompt: str, model: str | None = None) -> str:
        client = self._get_client()
        model_name = model or "gemini-2.0-flash"
        try:
            logger.info("Calling Gemini model: %s", model_name)
            response = client.models.generate_content(model=model_name, contents=prompt)
            return response.text or ""
        except Exception as e:
            raise ProviderError(f"Gemini API error: {e}") from e


class OpenAIProvider(LLMProvider):
    def __init__(self, api_key: str) -> None:
        super().__init__(api_key)
        self._client: Any = None

    @property
    def name(self) -> str:
        return "openai"

    def _get_client(self) -> Any:
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self._api_key)
            except ImportError as e:
                raise ProviderNotAvailableError(
                    "OpenAI SDK not installed. Install with: pip install openai"
                ) from e
        return self._client

    def generate(self, prompt: str, model: str | None = None) -> str:
        client = self._get_client()
        model_name = model or "gpt-4o"
        try:
            logger.info("Calling OpenAI model: %s", model_name)
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            raise ProviderError(f"OpenAI API error: {e}") from e


class AnthropicProvider(LLMProvider):
    def __init__(self, api_key: str) -> None:
        super().__init__(api_key)
        self._client: Any = None

    @property
    def name(self) -> str:
        return "anthropic"

    def _get_client(self) -> Any:
        if self._client is None:
            try:
                import anthropic
                self._client = anthropic.Anthropic(api_key=self._api_key)
            except ImportError as e:
                raise ProviderNotAvailableError(
                    "Anthropic SDK not installed. Install with: pip install anthropic"
                ) from e
        return self._client

    def generate(self, prompt: str, model: str | None = None) -> str:
        client = self._get_client()
        model_name = model or "claude-sonnet-4-20250514"
        try:
            logger.info("Calling Anthropic model: %s", model_name)
            response = client.messages.create(
                model=model_name,
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text or ""
        except Exception as e:
            raise ProviderError(f"Anthropic API error: {e}") from e


def create_provider(provider_name: str, api_key: str) -> LLMProvider:
    mapping: dict[str, type[LLMProvider]] = {
        "gemini": GeminiProvider,
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
    }
    cls = mapping.get(provider_name.lower().strip())
    if cls is None:
        raise ProviderNotAvailableError(
            f"Unknown provider: '{provider_name}'. Supported: {', '.join(mapping)}"
        )
    logger.info("Creating provider: %s", provider_name)
    return cls(api_key=api_key)
