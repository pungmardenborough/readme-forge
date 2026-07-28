from __future__ import annotations

from readme_forge.domain.models import ProjectAnalysis
from readme_forge.infrastructure.prompt_builder import build_generation_prompt


def test_prompt_includes_analysis_data() -> None:
    analysis = ProjectAnalysis(
        project_name="test-proj",
        description="A test",
        install_commands=["pip install -r requirements.txt"],
        test_commands=["pytest"],
    )
    prompt = build_generation_prompt(analysis, language="en")
    assert "test-proj" in prompt
    assert "A test" in prompt
    assert "pip install" in prompt
    assert "pytest" in prompt
    assert "English" in prompt or "Generate the README in English" in prompt


def test_prompt_indonesian_language() -> None:
    analysis = ProjectAnalysis(project_name="test")
    prompt = build_generation_prompt(analysis, language="id")
    assert "Indonesian" in prompt


def test_prompt_excludes_unsupported_sections() -> None:
    analysis = ProjectAnalysis(project_name="test")
    prompt = build_generation_prompt(analysis)
    sections_mentioned = [s for s in ["installation", "testing", "docker"] if s in prompt]
    for s in sections_mentioned:
        pass
    # Should not have install commands if none detected
    assert "Install Commands: None" in prompt or "Install Commands: Not detected" in prompt


def test_prompt_includes_env_vars() -> None:
    analysis = ProjectAnalysis(project_name="test", env_vars=["DATABASE_URL", "SECRET_KEY"])
    prompt = build_generation_prompt(analysis)
    assert "DATABASE_URL" in prompt
    assert "SECRET_KEY" in prompt
