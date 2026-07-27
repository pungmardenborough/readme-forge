from __future__ import annotations

from pathlib import Path
from typing import Any

from ...domain.ports.tool import Tool


class ReadFileTool(Tool):
    def __init__(self, workspace: str = "."):
        self._workspace = Path(workspace).resolve()

    @property
    def name(self) -> str:
        return "read"

    @property
    def description(self) -> str:
        return "Read the contents of a file. Returns the full file content."

    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to read, relative to workspace root",
                },
            },
            "required": ["file_path"],
        }

    def execute(self, arguments: dict[str, Any]) -> str:
        raw_path = arguments.get("file_path", "")
        target = self._resolve(raw_path)
        if not target:
            return f"Error: path '{raw_path}' is outside workspace"
        if not target.exists():
            return f"Error: file not found: {raw_path}"
        if not target.is_file():
            return f"Error: not a file: {raw_path}"
        try:
            content = target.read_text(encoding="utf-8")
            return f"```\n{content}\n```"
        except Exception as e:
            return f"Error reading file: {e}"

    def _resolve(self, raw_path: str) -> Path | None:
        candidate = (self._workspace / raw_path).resolve()
        try:
            candidate.relative_to(self._workspace)
        except ValueError:
            return None
        return candidate
