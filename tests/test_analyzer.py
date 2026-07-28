from __future__ import annotations

from pathlib import Path

from readme_forge.domain.interfaces import ScannedFile
from readme_forge.infrastructure.analyzer import DefaultRepositoryAnalyzer


def _make_scanned(path: str, content: str) -> ScannedFile:
    return ScannedFile(path=Path(path), content=content, size=len(content.encode("utf-8")))


def test_analyze_python_project() -> None:
    files = [
        _make_scanned("pyproject.toml", """[project]
name = "mylib"
description = "A library"
version = "0.1.0"
dependencies = ["click"]
"""),
        _make_scanned("src/main.py", "def main(): pass"),
        _make_scanned("requirements.txt", "click\npytest"),
        _make_scanned(".env.example", "DATABASE_URL=\nDEBUG=\n"),
    ]
    analyzer = DefaultRepositoryAnalyzer()
    analysis = analyzer.analyze(files, Path("/repo"))
    assert analysis.project_name == "mylib"
    assert analysis.description == "A library"
    assert any(l.name == "Python" for l in analysis.languages)
    assert any(pm.name == "pip" for pm in analysis.package_managers)
    assert len(analysis.env_vars) >= 2


def test_analyze_js_project() -> None:
    files = [
        _make_scanned("package.json", """{
  "name": "web-app",
  "description": "A web app",
  "scripts": { "test": "jest", "start": "node index.js" },
  "bin": { "web-app": "./index.js" },
  "license": "MIT"
}"""),
        _make_scanned("index.js", "console.log('hello')"),
    ]
    analyzer = DefaultRepositoryAnalyzer()
    analysis = analyzer.analyze(files, Path("/repo"))
    assert analysis.project_name == "web-app"
    assert analysis.description == "A web app"
    assert len(analysis.entry_points) > 0
    assert any("test" in c for c in analysis.test_commands)
    assert any("start" in c for c in analysis.run_commands)
    assert analysis.license_type == "MIT"


def test_analyze_env_vars_redacted() -> None:
    files = [
        _make_scanned(".env.example", "DATABASE_URL=postgres://...\nSECRET_KEY=abc123\nDEBUG=true\n"),
    ]
    analyzer = DefaultRepositoryAnalyzer()
    analysis = analyzer.analyze(files, Path("/repo"))
    assert "DATABASE_URL" in analysis.env_vars
    assert "SECRET_KEY" in analysis.env_vars
    assert "DEBUG" in analysis.env_vars


def test_analyze_docker_detection() -> None:
    files = [
        _make_scanned("Dockerfile", "FROM python:3.11"),
        _make_scanned("docker-compose.yml", "version: '3'"),
    ]
    analyzer = DefaultRepositoryAnalyzer()
    analysis = analyzer.analyze(files, Path("/repo"))
    assert analysis.has_docker is True
    assert analysis.has_docker_compose is True


def test_analyze_empty_repo() -> None:
    analyzer = DefaultRepositoryAnalyzer()
    analysis = analyzer.analyze([], Path("/repo"))
    assert analysis.project_name is None
    assert analysis.languages == []
    assert analysis.file_count == 0


def test_analyze_builds_structure() -> None:
    files = [
        _make_scanned("src/main.py", "x=1"),
        _make_scanned("src/utils/helper.py", "y=2"),
        _make_scanned("README.md", "# Project"),
    ]
    analyzer = DefaultRepositoryAnalyzer()
    analysis = analyzer.analyze(files, Path("/repo"))
    assert "src" in analysis.project_structure
    assert "main.py" in analysis.project_structure
    assert "helper.py" in analysis.project_structure
