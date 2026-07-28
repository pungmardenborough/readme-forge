# AI CLI Assistant

[![CI](https://github.com/pungmardenborough/AI-CLI-Assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/pungmardenborough/AI-CLI-Assistant/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A multi-provider AI coding assistant that runs in your terminal. Chat with OpenAI, Anthropic, or Gemini models, read and edit files, run commands — all without leaving the command line.

## What's New in v1.1.0

- **Native Gemini tool calling** — Fixed `400 INVALID_ARGUMENT` error caused by missing `thought_signature` in Gemini `FunctionCall` parts. Native `Content`/`Part` objects are now preserved between turns instead of being reconstructed from generic data.
- **Recursive tool execution** — `ChatUseCase` now owns the tool execution loop, supporting recursive tool calls up to depth 5. Removed the separate `ToolExecutionUseCase`.
- **Provider-agnostic native data** — `ToolCall.native` field allows providers to attach native SDK objects without leaking types into the domain layer.

## Features

- **Multi-provider** — Switch between OpenAI, Anthropic, and Gemini
- **File tools** — Read and edit files in your project
- **Shell access** — Run bash commands through the assistant
- **Chat history** — Persistent conversation history
- **Rich UI** — Syntax highlighting, markdown rendering, color themes
- **Docker** — Run isolated or in containerized environments
- **Clean Architecture** — Modular, testable, extensible codebase

## Installation

### pip

```bash
pip install ai-cli
```

### From source

```bash
git clone https://github.com/pungmardenborough/AI-CLI-Assistant.git
cd ai-cli
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -e .
```

### Docker

```bash
docker compose build
docker compose run --rm ai-cli
```

## Configuration

Copy `.env.example` to `.env` and add at least one API key:

```bash
cp .env.example .env
```

```ini
# Pick your provider
AI_CLI_PROVIDER=openai

# Add your keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GEMINI_API_KEY=...

# Optional: override model
AI_CLI_MODEL=gpt-4o
```

## Usage

```bash
# Start interactive chat
ai-cli

# One-shot query
ai-cli "explain this codebase to me"

# Use a specific provider
ai-cli --provider anthropic

# Pipe input
cat main.py | ai-cli "review this code"
```

### Built-in tools

Once in the chat, the assistant can use these tools:

| Tool | Description |
|------|-------------|
| `read` | Read file contents |
| `edit` | Edit or create files |
| `bash` | Run shell commands |
| `search` | Search code with grep/glob |

## Project Structure

```
ai_cli/
├── domain/                 # Enterprise business rules
│   ├── entities/           # Core data structures
│   ├── ports/              # Interface abstractions
│   └── use_cases/          # Application-specific rules
│       └── chat.py         # Tool execution loop (recursive, depth=5)
├── infrastructure/         # Framework & adapters
│   ├── config/             # Environment configuration
│   ├── llm/                # AI provider implementations
│   │   ├── gemini_provider.py  # Native Content/Part preservation
│   │   ├── openai_provider.py
│   │   └── anthropic_provider.py
│   ├── filesystem/
│   ├── persistence/        # JSON conversation history
│   └── logging/
└── interface/              # External interfaces
    ├── cli/                # Terminal UI (Rich)
    └── tools/              # Assistant tools (read, edit, bash, search)
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Lint
ruff check ai_cli/

# Type check
mypy ai_cli/

# Test
pytest

# Test with coverage
pytest --cov=ai_cli --cov-report=html
```

## License

MIT
