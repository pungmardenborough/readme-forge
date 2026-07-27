from __future__ import annotations

import argparse
import sys


def entry() -> None:
    parser = argparse.ArgumentParser(
        description="AI CLI Assistant — Multi-provider coding assistant for the terminal",
    )
    parser.add_argument(
        "query",
        nargs="?",
        help="One-shot query (omit for interactive mode)",
    )
    parser.add_argument(
        "--provider",
        "-p",
        help="LLM provider (openai, anthropic, gemini)",
    )
    parser.add_argument(
        "--model",
        "-m",
        help="Model name override",
    )
    parser.add_argument(
        "--env-file",
        help="Path to .env file",
        default=None,
    )

    args = parser.parse_args()
    _run(args)


def _run(args: argparse.Namespace) -> None:
    from .infrastructure.config.settings import Settings

    settings = Settings.from_env(args.env_file)

    if args.provider:
        settings.provider = args.provider
    if args.model:
        settings.model = args.model

    from .interface.cli.app import ChatApp

    app = ChatApp(settings)

    if args.query:
        app.run_one_shot(args.query)
    elif not sys.stdin.isatty():
        query = sys.stdin.read()
        app.run_one_shot(query)
    else:
        app.run_interactive()


if __name__ == "__main__":
    entry()
