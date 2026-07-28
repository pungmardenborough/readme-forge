from __future__ import annotations

from pathlib import Path

from readme_forge.domain.exceptions import RepositoryNotFoundError, ScannerError
from readme_forge.domain.interfaces import RepositoryScanner, ScannedFile
from readme_forge.utils.logging import get_logger

logger = get_logger("scanner")

IGNORED_DIRS = frozenset({
    ".git", ".venv", "node_modules", "dist", "build", "coverage",
    "__pycache__", ".eggs", ".tox", ".nox", ".mypy_cache", ".ruff_cache",
    ".pytest_cache", "venv", "env", ".svn", ".hg",
})

BINARY_EXTENSIONS = frozenset({
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg",
    ".woff", ".woff2", ".ttf", ".eot",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar",
    ".exe", ".dll", ".so", ".dylib", ".bin",
    ".o", ".a", ".lib", ".obj",
    ".pyc", ".pyo", ".pyd",
    ".whl", ".egg",
    ".cur",
    ".mp3", ".mp4", ".avi", ".mov", ".wav", ".flac",
    ".otf",
})


def _is_binary(path: Path) -> bool:
    return path.suffix.lower() in BINARY_EXTENSIONS


def _should_ignore_dir(name: str) -> bool:
    return name in IGNORED_DIRS or name.startswith(".")


def _load_gitignore(repo_path: Path) -> list[str]:
    gi = repo_path / ".gitignore"
    if gi.is_file():
        try:
            return [line.rstrip("\n") for line in gi.read_text(encoding="utf-8", errors="replace").splitlines()
                    if line.strip() and not line.strip().startswith("#")]
        except OSError as e:
            logger.warning("Failed to read .gitignore: %s", e)
    return []


def _matches_gitignore(path: Path, repo_path: Path, patterns: list[str]) -> bool:
    if not patterns:
        return False
    try:
        rel = str(path.relative_to(repo_path)).replace("\\", "/")
    except ValueError:
        return False
    for pat in patterns:
        pat_stripped = pat.strip().rstrip("/")
        if not pat_stripped:
            continue
        if pat_stripped.endswith("/*"):
            prefix = pat_stripped[:-2]
            if rel == prefix or rel.startswith(prefix + "/"):
                return True
        if pat_stripped.startswith("/") and (
            rel == pat_stripped[1:] or rel.startswith(pat_stripped[1:] + "/")
        ):
            return True
        try:
            from fnmatch import fnmatch
            if fnmatch(rel, pat_stripped):
                return True
            if fnmatch(rel, pat_stripped + "/*"):
                return True
        except Exception:
            pass
        stripped = pat_stripped.rstrip("/")
        if pat_stripped.endswith("/") and (rel == stripped or rel.startswith(pat_stripped)):
            return True
        if "/" not in pat_stripped.rstrip("/"):
            for part in Path(rel).parts:
                try:
                    if fnmatch(part, pat_stripped):
                        return True
                except Exception:
                    pass
    return False


class DefaultRepositoryScanner(RepositoryScanner):
    def scan(self, repo_path: Path, max_files: int = 500) -> list[ScannedFile]:
        repo_path = repo_path.resolve()
        if not repo_path.is_dir():
            raise RepositoryNotFoundError(f"Repository path does not exist: {repo_path}")

        gitignore_patterns = _load_gitignore(repo_path)
        files: list[ScannedFile] = []
        total_bytes = 0
        max_total = 500_000

        logger.info("Scanning repository: %s", repo_path)

        try:
            entries = sorted(repo_path.rglob("*"))
        except OSError as e:
            raise ScannerError(f"Failed to scan repository: {e}") from e

        for entry in entries:
            if not entry.is_file():
                continue
            rel = entry.relative_to(repo_path)
            if any(_should_ignore_dir(p) for p in rel.parts[:-1]):
                continue
            if _is_binary(entry):
                continue
            if _matches_gitignore(entry, repo_path, gitignore_patterns):
                continue
            if len(files) >= max_files:
                logger.warning("Reached max file limit (%d), stopping scan", max_files)
                break
            try:
                stat = entry.stat()
                if stat.st_size > 100_000:
                    continue
                content = entry.read_text(encoding="utf-8", errors="replace")
            except (OSError, UnicodeDecodeError, LookupError):
                continue
            if not content.strip():
                continue
            if total_bytes + len(content.encode("utf-8")) > max_total:
                continue
            total_bytes += len(content.encode("utf-8"))
            files.append(ScannedFile(path=rel, content=content, size=stat.st_size))

        logger.info("Scanned %d files", len(files))
        return files
