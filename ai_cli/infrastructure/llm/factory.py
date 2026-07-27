from __future__ import annotations

from ...domain.ports.llm_provider import LLMProvider
from ..config.settings import Settings
from .anthropic_provider import AnthropicProvider
from .gemini_provider import GeminiProvider
from .openai_provider import OpenAIProvider


def create_provider(settings: Settings) -> LLMProvider:
    provider_name = settings.provider.lower()

    if provider_name == "openai":
        api_key = settings.api_keys.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required for OpenAI provider")
        return OpenAIProvider(
            api_key=api_key,
            model=settings.model or "gpt-4o",
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
        )

    if provider_name == "anthropic":
        api_key = settings.api_keys.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY is required for Anthropic provider")
        return AnthropicProvider(
            api_key=api_key,
            model=settings.model or "claude-sonnet-4-20250514",
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
        )

    if provider_name == "gemini":
        api_key = settings.api_keys.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required for Gemini provider")
        return GeminiProvider(
            api_key=api_key,
            model=settings.model or "gemini-2.5-flash",
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
        )

    raise ValueError(f"Unknown provider: {provider_name}")
