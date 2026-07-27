import os
from pathlib import Path
from unittest.mock import patch

from ai_cli.infrastructure.config.settings import Settings


@patch.dict(os.environ, {
    "AI_CLI_PROVIDER": "anthropic",
    "AI_CLI_MODEL": "claude-sonnet-4-20250514",
    "OPENAI_API_KEY": "sk-test",
}, clear=True)
def test_settings_from_env():
    settings = Settings.from_env(env_file=None)
    assert settings.provider == "anthropic"
    assert settings.model == "claude-sonnet-4-20250514"
    assert settings.api_keys["OPENAI_API_KEY"] == "sk-test"


def test_settings_defaults():
    with patch.dict(os.environ, {}, clear=True):
        settings = Settings.from_env()
        assert settings.provider == "openai"
        assert settings.model is None
        assert settings.max_tokens == 4096
        assert settings.temperature == 0.7
