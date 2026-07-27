from __future__ import annotations

from rich.console import Console, Group
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule
from rich.syntax import Syntax
from rich.text import Text

from ...domain.entities.message import Message, Role


def display_message(console: Console, message: Message) -> None:
    role_colors = {
        Role.SYSTEM: "dim",
        Role.USER: "bold cyan",
        Role.ASSISTANT: "bold green",
        Role.TOOL: "yellow",
    }
    role_labels = {
        Role.SYSTEM: "system",
        Role.USER: "you",
        Role.ASSISTANT: "assistant",
        Role.TOOL: "tool",
    }
    label = role_labels.get(message.role, message.role.value)
    color = role_colors.get(message.role, "white")
    header = Text(f"  {label}", style=color)

    if message.role == Role.TOOL:
        content = Text(message.content[:2000])
        if len(message.content) > 2000:
            content.append(f"\n... (truncated, {len(message.content)} chars total)", style="dim")
        console.print(Panel(content, header=str(header), border_style=color))
        return

    if message.role == Role.ASSISTANT and message.content:
        md = Markdown(message.content)
        console.print(Panel(md, header=str(header), border_style="green"))
    elif message.content:
        console.print(Panel(message.content, header=str(header), border_style=color))
    else:
        console.print(Panel("...", header=str(header), border_style="dim"))


def display_tool_call(console: Console, name: str, args: str) -> None:
    console.print(
        Panel(
            Syntax(f"🔧 {name}({args})", "python", word_wrap=True),
            title="tool call",
            border_style="blue",
        )
    )


def display_error(console: Console, message: str) -> None:
    console.print(Panel(message, title="error", border_style="red"))
