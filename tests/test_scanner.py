from __future__ import annotations

from pathlib import Path

import pytest

from readme_forge.infrastructure.scanner import DefaultRepositoryScanner


def test_scan_python_repo(sample_python_repo: Path) -> None:
    scanner = DefaultRepositoryScanner()
    files = scanner.scan(sample_python_repo)
    paths = {str(f.path).replace("\\", "/") for f in files}
    assert "pyproject.toml" in paths
    assert "requirements.txt" in paths
    assert "src/main.py" in paths
    assert ".env.example" in paths
    assert "Dockerfile" in paths


def test_scan_js_repo(sample_js_repo: Path) -> None:
    scanner = DefaultRepositoryScanner()
    files = scanner.scan(sample_js_repo)
    paths = {str(f.path) for f in files}
    assert "package.json" in paths
    assert "index.js" in paths
    assert ".env.example" in paths


def test_scan_nonexistent_repo() -> None:
    scanner = DefaultRepositoryScanner()
    with pytest.raises(Exception):
        scanner.scan(Path("/nonexistent/path"))


def test_scan_respects_gitignore(temp_repo: Path) -> None:
    (temp_repo / ".gitignore").write_text("secrets.txt\n")
    (temp_repo / "secrets.txt").write_text("key=123")
    (temp_repo / "public.txt").write_text("hello")
    scanner = DefaultRepositoryScanner()
    files = scanner.scan(temp_repo)
    paths = {str(f.path).replace("\\", "/") for f in files}
    assert "public.txt" in paths
    assert "secrets.txt" not in paths


def test_scan_ignores_common_dirs(temp_repo: Path) -> None:
    (temp_repo / ".venv" / "lib").mkdir(parents=True)
    (temp_repo / ".venv" / "lib" / "site.py").write_text("x=1")
    (temp_repo / "node_modules" / "pkg").mkdir(parents=True)
    (temp_repo / "node_modules" / "pkg" / "index.js").write_text("hi")
    (temp_repo / "__pycache__").mkdir(parents=True)
    (temp_repo / "__pycache__" / "cache.pyc").write_text("abc")
    (temp_repo / "real.py").write_text("print('ok')")
    scanner = DefaultRepositoryScanner()
    files = scanner.scan(temp_repo)
    paths = {str(f.path).replace("\\", "/") for f in files}
    assert "real.py" in paths
    for bad in (".venv", "node_modules", "__pycache__"):
        assert not any(bad in p for p in paths), f"Found {bad} in scanned files"


def test_scan_max_files_limit(temp_repo: Path) -> None:
    for i in range(20):
        (temp_repo / f"file{i}.txt").write_text(f"content{i}")
    scanner = DefaultRepositoryScanner()
    files = scanner.scan(temp_repo, max_files=5)
    assert len(files) <= 5
