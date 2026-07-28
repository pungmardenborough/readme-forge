from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from readme_forge.config import Settings
from readme_forge.domain.exceptions import (
    ConfigurationError,
    ReadmeForgeError,
)
from readme_forge.domain.interfaces import (
    GenerationResult,
    RepositoryAnalyzer,
    RepositoryScanner,
)
from readme_forge.infrastructure.analyzer import DefaultRepositoryAnalyzer
from readme_forge.infrastructure.llm_providers import create_provider
from readme_forge.infrastructure.prompt_builder import build_generation_prompt
from readme_forge.infrastructure.scanner import DefaultRepositoryScanner
from readme_forge.infrastructure.writer import write_readme
from readme_forge.utils.logging import get_logger

logger = get_logger("use_case")


@dataclass
class GenerateReadmeRequest:
    repo_path: Path
    provider: str = ""
    model: str | None = None
    output: Path | None = None
    preview: bool = False
    force: bool = False
    language: str = "en"
    max_files: int = 500


class GenerateReadmeUseCase:
    def __init__(
        self,
        settings: Settings,
        scanner: RepositoryScanner | None = None,
        analyzer: RepositoryAnalyzer | None = None,
    ) -> None:
        self._settings = settings
        self._scanner = scanner or DefaultRepositoryScanner()
        self._analyzer = analyzer or DefaultRepositoryAnalyzer()

    def execute(self, request: GenerateReadmeRequest) -> GenerationResult:
        repo_path = request.repo_path.resolve()

        logger.info("Analyzing repository: %s", repo_path)

        scanned = self._scanner.scan(repo_path, max_files=request.max_files)
        if not scanned:
            raise ReadmeForgeError("No readable files found in repository.")

        analysis = self._analyzer.analyze(scanned, repo_path)
        logger.info("Analysis complete: %d languages, %d files",
                     len(analysis.languages), analysis.file_count)

        provider_name = request.provider or self._settings.resolve_provider()
        if not provider_name:
            raise ConfigurationError(
                "No LLM provider specified. Use --provider or set README_FORGE_PROVIDER."
            )

        api_key = self._resolve_api_key(provider_name)
        provider = create_provider(provider_name, api_key)
        model = self._settings.resolve_model(request.model)

        prompt = build_generation_prompt(analysis, language=request.language)

        logger.info("Generating README with %s (model: %s)", provider_name, model or "default")
        markdown = provider.generate(prompt, model=model)

        output_path = request.output or Path(self._settings.default_output)
        write_readme(markdown, output=output_path, force=request.force, preview=request.preview)

        return GenerationResult(
            markdown=markdown,
            provider=provider.name,
            model=model or "default",
            sections=analysis.supported_sections,
        )

    def _resolve_api_key(self, provider: str) -> str:
        mapping = {
            "gemini": self._settings.gemini_api_key,
            "openai": self._settings.openai_api_key,
            "anthropic": self._settings.anthropic_api_key,
        }
        key = mapping.get(provider.lower().strip())
        if not key:
            raise ConfigurationError(
                f"API key not configured for '{provider}'. "
                f"Set {provider.upper()}_API_KEY environment variable."
            )
        return key
