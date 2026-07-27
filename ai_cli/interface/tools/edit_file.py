from __future__ import annotations

from pathlib import Path
from typing import Any

from ...domain.ports.tool import Tool


class EditFileTool(Tool):
    def __init__(self, workspace: str = "."):
        self._workspace = Path(workspace).resolve()

    @property
    def name(self) -> str:
        return "edit"

    @property
    def description(self) -> str:
        return "Create a new file or edit an existing file. Overwrites the entire file."

    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file, relative to workspace root",
                },
                "content": {
                    "type": "string",
                    "description": "Full new content for the file",
                },
            },
            "required": ["file_path", "content"],
        }

    def execute(self, arguments: dict[str, Any]) -> str:
        raw_path = arguments.get("file_path", "")
        content = arguments.get("content", "")
        target = self._resolve(raw_path)
        if not target:
            return f"Error: path '{raw_path}' is outside workspace"
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            return f"File {raw_path} written ({len(content)} chars)"
        except Exception as e:
            return f"Error writing file: {e}"

    def _resolve(self, raw_path: str) -> Path | None:
        candidate = (self._workspace / raw_path).resolve()
        try:
            candidate.relative_to(self._workspace)
        except ValueError:
            return None
        return candidate
