from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


@dataclass
class Settings:
    provider: str = "openai"
    model: str | None = None
    max_tokens: int = 4096
    temperature: float = 0.7
    system_prompt: str = "You are an expert software engineer assistant."
    history_dir: str = "./chat_history"
    log_level: str = "INFO"
    log_dir: str = "./logs"

    api_keys: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_env(cls, env_file: str | None = None) -> Settings:
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()

        keys = {}
        for provider_key in ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"]:
            val = os.getenv(provider_key, "")
            if val:
                keys[provider_key] = val

        return cls(
            provider=os.getenv("AI_CLI_PROVIDER", "openai"),
            model=os.getenv("AI_CLI_MODEL") or None,
            max_tokens=int(os.getenv("AI_CLI_MAX_TOKENS", "4096")),
            temperature=float(os.getenv("AI_CLI_TEMPERATURE", "0.7")),
            system_prompt=os.getenv("AI_CLI_SYSTEM_PROMPT", cls.system_prompt),
            history_dir=os.getenv("AI_CLI_HISTORY_DIR", "./chat_history"),
            log_level=os.getenv("AI_CLI_LOG_LEVEL", "INFO"),
            log_dir=os.getenv("AI_CLI_LOG_DIR", "./logs"),
            api_keys=keys,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "system_prompt": self.system_prompt,
            "history_dir": self.history_dir,
            "log_level": self.log_level,
            "log_dir": self.log_dir,
        }
