from __future__ import annotations

from pathlib import Path

import pytest

from readme_forge.config import Settings
from readme_forge.domain.exceptions import ConfigurationError
from readme_forge.domain.models import ProjectAnalysis
from readme_forge.infrastructure.scanner import DefaultRepositoryScanner
from readme_forge.infrastructure.analyzer import DefaultRepositoryAnalyzer
from readme_forge.use_cases.generate_readme import GenerateReadmeRequest, GenerateReadmeUseCase


class FakeProvider:
    def __init__(self, name: str = "fake") -> None:
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    def generate(self, prompt: str, model: str | None = None) -> str:
        return "# Fake README\n\nGenerated content."


class FakeScanner(DefaultRepositoryScanner):
    def scan(self, repo_path: Path, max_files: int = 500):
        return []


def test_use_case_no_provider_raises(temp_repo: Path) -> None:
    settings = Settings()
    use_case = GenerateReadmeUseCase(settings)
    request = GenerateReadmeRequest(repo_path=temp_repo)
    with pytest.raises(ConfigurationError):
        use_case.execute(request)


def test_use_case_empty_repo_raises(temp_repo: Path) -> None:
    settings = Settings(provider="gemini", gemini_api_key="test-key")
    use_case = GenerateReadmeUseCase(settings, scanner=FakeScanner())
    request = GenerateReadmeRequest(repo_path=temp_repo, provider="gemini")
    with pytest.raises(Exception):
        use_case.execute(request)
