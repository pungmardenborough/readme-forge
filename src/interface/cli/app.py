from __future__ import annotations

from typing import Any

from rich.console import Console
from rich.prompt import Prompt
from rich.rule import Rule

from ...domain.entities.message import Message, Role
from ...domain.entities.tool_call import ToolCall
from ...domain.use_cases.chat import ChatUseCase
from ...domain.use_cases.tool_execution import ToolExecutionUseCase
from ...infrastructure.config.settings import Settings
from ...infrastructure.llm.factory import create_provider
from ...infrastructure.logging.logger import setup_logger
from ...infrastructure.persistence.history_store import JSONHistoryStore
from ..tools.bash import BashTool
from ..tools.edit_file import EditFileTool
from ..tools.read_file import ReadFileTool
from ..tools.registry import ToolRegistry
from ..tools.search import SearchTool
from .formatter import display_error, display_message, display_tool_call


class ChatApp:
    def __init__(self, settings: Settings):
        self._console = Console()
        self._log = setup_logger(
            level=settings.log_level,
            log_dir=settings.log_dir,
        )

        provider = create_provider(settings)
        self._repository = JSONHistoryStore(settings.history_dir)

        tools = [ReadFileTool(), EditFileTool(), BashTool(), SearchTool()]
        tool_registry = ToolRegistry(tools)
        self._tool_executor = ToolExecutionUseCase(
            tools={t.name: t for t in tools}
        )

        self._chat_use_case = ChatUseCase(
            provider=provider,
            repository=self._repository,
            system_prompt=settings.system_prompt,
        )

        self._provider = provider
        self._tools_schema = tool_registry.to_llm_schema()
        self._current_conversation_id: str | None = None

    def run_one_shot(self, query: str) -> None:
        conv = self._chat_use_case.execute(
            user_input=query,
            conversation_id=self._current_conversation_id,
            tools_schema=self._tools_schema,
        )

        self._current_conversation_id = conv.id
        self._process_tool_calls(conv)

        for msg in conv.messages:
            if msg.role not in (Role.SYSTEM, Role.USER):
                self._console.print(msg.content)

    def run_interactive(self) -> None:
        self._console.print(Rule("[bold]AI CLI Assistant[/bold]", style="cyan"))
        self._console.print("[dim]Type /help for commands, /exit to quit[/dim]\n")

        while True:
            try:
                user_input = Prompt.ask("[bold cyan]>[/bold cyan]")
            except (EOFError, KeyboardInterrupt):
                self._console.print()
                break

            if not user_input.strip():
                continue
            if user_input.startswith("/"):
                self._handle_command(user_input)
                continue

            conv = self._chat_use_case.execute(
                user_input=user_input,
                conversation_id=self._current_conversation_id,
                tools_schema=self._tools_schema,
            )

            self._current_conversation_id = conv.id
            self._process_tool_calls(conv)

            for msg in conv.messages:
                if msg.role not in (Role.SYSTEM, Role.USER):
                    display_message(self._console, msg)

    def _handle_command(self, cmd: str) -> None:
        parts = cmd.strip().split()
        command = parts[0].lower()

        if command in ("/exit", "/quit"):
            raise SystemExit(0)
        elif command == "/help":
            self._console.print(
                "[bold]Commands:[/bold]\n"
                "  /exit       Exit the assistant\n"
                "  /quit       Exit the assistant\n"
                "  /new        Start a new conversation\n"
                "  /history    List previous conversations\n"
                "  /load <id>  Load a previous conversation\n"
                "  /help       Show this message"
            )
        elif command == "/new":
            self._current_conversation_id = None
            self._console.print("[dim]New conversation started[/dim]")
        elif command == "/history":
            ids = self._repository.list_ids()
            if ids:
                for cid in ids[:10]:
                    self._console.print(f"  {cid}")
            else:
                self._console.print("[dim]No history[/dim]")
        elif command == "/load":
            if len(parts) > 1:
                self._current_conversation_id = parts[1]
                conv = self._repository.load(parts[1])
                if conv:
                    self._console.print(f"[dim]Loaded conversation {parts[1]}[/dim]")
                else:
                    display_error(self._console, f"Conversation {parts[1]} not found")
            else:
                display_error(self._console, "Usage: /load <conversation_id>")
        else:
            display_error(self._console, f"Unknown command: {command}")

    def _process_tool_calls(self, conv: Any) -> None:
        tool_messages = [
            m for m in conv.messages
            if m.role == Role.ASSISTANT and m.tool_call_id
        ]
        if not tool_messages:
            return

        for tm in tool_messages:
            if tm.tool_name and tm.metadata.get("arguments"):
                display_tool_call(self._console, tm.tool_name, str(tm.metadata["arguments"]))
                tc = ToolCall(
                    id=tm.tool_call_id or "",
                    name=tm.tool_name,
                    arguments=tm.metadata["arguments"],
                )
                result = self._tool_executor.execute(tc)
                conv.add_message(Message(
                    role=Role.TOOL,
                    content=result,
                    tool_call_id=tc.id,
                    tool_name=tc.name,
                ))

        response, tool_calls = self._provider.chat(
            messages=conv.messages,
            tools=self._tools_schema,
        )
        if response:
            conv.add_message(Message(role=Role.ASSISTANT, content=response))
        self._repository.save(conv)
