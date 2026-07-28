from __future__ import annotations

import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def temp_repo() -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        (repo / "README.md").write_text("# Old Readme")
        yield repo


@pytest.fixture
def sample_python_repo() -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        (repo / "pyproject.toml").write_text("""[project]
name = "demo-project"
description = "A demo project"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["click>=8.0"]
""")
        (repo / "src").mkdir()
        (repo / "src" / "main.py").write_text("def main(): pass")
        (repo / "requirements.txt").write_text("click\npytest")
        (repo / ".env.example").write_text("DATABASE_URL=\nSECRET_KEY=\n")
        (repo / "Dockerfile").write_text("FROM python:3.11\nCOPY . /app\n")
        (repo / ".gitignore").write_text("*.pyc\n__pycache__/\n")
        yield repo


@pytest.fixture
def sample_js_repo() -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        (repo / "package.json").write_text("""{
  "name": "web-app",
  "description": "A web application",
  "scripts": {
    "start": "node index.js",
    "test": "jest"
  },
  "bin": {
    "web-app": "./index.js"
  },
  "license": "MIT"
}""")
        (repo / "index.js").write_text("console.log('hello')")
        (repo / ".env.example").write_text("API_KEY=\nPORT=3000\n")
        yield repo
