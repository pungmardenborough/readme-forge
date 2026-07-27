from __future__ import annotations

import fnmatch
import re
from pathlib import Path
from typing import Any

from ...domain.ports.tool import Tool


class SearchTool(Tool):
    def __init__(self, workspace: str = "."):
        self._workspace = Path(workspace).resolve()
        self._ignore_dirs = {".git", "__pycache__", "node_modules", ".venv", "venv", ".tox", "dist", "build", ".ruff_cache", ".mypy_cache", ".pytest_cache"}

    @property
    def name(self) -> str:
        return "search"

    @property
    def description(self) -> str:
        return "Search files by name (glob) or content (regex) in the workspace."

    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "pattern": {
                    "type": "string",
                    "description": "Search pattern (glob for file names, regex for content search)",
                },
                "mode": {
                    "type": "string",
                    "enum": ["glob", "grep"],
                    "description": "'glob' to find files by name pattern, 'grep' to search file contents",
                },
                "include": {
                    "type": "string",
                    "description": "File glob pattern to filter (e.g. '*.py')",
                },
            },
            "required": ["pattern", "mode"],
        }

    def execute(self, arguments: dict[str, Any]) -> str:
        pattern = arguments.get("pattern", "")
        mode = arguments.get("mode", "glob")
        include = arguments.get("include", "*")

        if mode == "glob":
            return self._glob(pattern)
        return self._grep(pattern, include)

    def _glob(self, pattern: str) -> str:
        matches: list[Path] = []
        for path in self._workspace.rglob(pattern):
            if not self._is_ignored(path):
                matches.append(path.relative_to(self._workspace))
        if not matches:
            return "No files found"
        matches.sort()
        lines = [str(m) for m in matches[:100]]
        if len(matches) > 100:
            lines.append(f"... and {len(matches) - 100} more")
        return "\n".join(lines)

    def _grep(self, pattern: str, include: str) -> str:
        results: list[str] = []
        try:
            regex = re.compile(pattern)
        except re.error as e:
            return f"Invalid regex: {e}"

        for path in self._workspace.rglob(include):
            if not path.is_file() or self._is_ignored(path):
                continue
            try:
                content = path.read_text(encoding="utf-8", errors="replace")
                for i, line in enumerate(content.splitlines(), 1):
                    if regex.search(line):
                        rel = path.relative_to(self._workspace)
                        results.append(f"{rel}:{i}: {line.strip()}")
                        if len(results) >= 100:
                            break
            except Exception:
                continue
        if not results:
            return "No matches found"
        return "\n".join(results[:100])

    def _is_ignored(self, path: Path) -> bool:
        for part in path.parts:
            if part in self._ignore_dirs:
                return True
        return False
