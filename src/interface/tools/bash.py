from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from ...domain.ports.tool import Tool


class BashTool(Tool):
    def __init__(self, workspace: str = "."):
        self._workspace = Path(workspace).resolve()

    @property
    def name(self) -> str:
        return "bash"

    @property
    def description(self) -> str:
        return "Execute a shell command in the workspace directory."

    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The shell command to execute",
                },
            },
            "required": ["command"],
        }

    def execute(self, arguments: dict[str, Any]) -> str:
        command = arguments.get("command", "")
        timeout = arguments.get("timeout", 30)
        if not command.strip():
            return "Error: empty command"

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                cwd=str(self._workspace),
                timeout=timeout,
            )
            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += result.stderr
            if result.returncode != 0:
                output += f"\nExit code: {result.returncode}"
            return output or "(no output)"
        except subprocess.TimeoutExpired:
            return f"Error: command timed out after {timeout}s"
        except Exception as e:
            return f"Error executing command: {e}"
