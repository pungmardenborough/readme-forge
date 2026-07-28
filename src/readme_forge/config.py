from __future__ import annotations

import os
from dataclasses import dataclass

from readme_forge.domain.exceptions import ConfigurationError


@dataclass
class Settings:
    gemini_api_key: str | None = None
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    provider: str = ""
    model: str = ""
    language: str = "en"
    max_files: int = 500
    max_file_size_bytes: int = 100_000
    max_total_context_bytes: int = 500_000
    default_output: str = "README.md"

    def resolve_provider(self) -> str:
        return (self.provider or "").lower().strip()

    def resolve_model(self, cli_model: str | None) -> str:
        return cli_model or self.model or ""

    def validate(self) -> None:
        p = self.resolve_provider()
        if not p:
            return
        key_map = {
            "gemini": self.gemini_api_key,
            "openai": self.openai_api_key,
            "anthropic": self.anthropic_api_key,
        }
        key = key_map.get(p)
        if not key:
            raise ConfigurationError(
                f"No API key found for provider '{p}'. "
                f"Set {p.upper()}_API_KEY environment variable."
            )


def load_settings() -> Settings:
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        provider=os.getenv("README_FORGE_PROVIDER", ""),
        model=os.getenv("README_FORGE_MODEL", ""),
        language=os.getenv("README_FORGE_LANGUAGE", "en"),
        max_files=int(os.getenv("README_FORGE_MAX_FILES", "500")),
    )
