from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from readme_forge.domain.models import ProjectAnalysis


@dataclass(frozen=True)
class ScannedFile:
    path: Path
    content: str
    size: int


class RepositoryScanner(ABC):
    @abstractmethod
    def scan(self, repo_path: Path, max_files: int = 500) -> list[ScannedFile]: ...


class RepositoryAnalyzer(ABC):
    @abstractmethod
    def analyze(self, files: list[ScannedFile], repo_path: Path) -> ProjectAnalysis: ...


class LLMProvider(ABC):
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    @abstractmethod
    def generate(self, prompt: str, model: str | None = None) -> str: ...

    @property
    @abstractmethod
    def name(self) -> str: ...


@dataclass(frozen=True)
class GenerationResult:
    markdown: str
    provider: str
    model: str
    sections: list[str]
