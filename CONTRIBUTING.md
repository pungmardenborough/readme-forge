# Contributing

Thank you for your interest in contributing to AI CLI Assistant.

## Development Setup

```bash
git clone https://github.com/yourusername/ai-cli.git
cd ai-cli
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
cp .env.example .env
# Edit .env with your API keys
```

## Code Quality

```bash
ruff check src/
mypy src/
pytest
```

## Commit Guidelines

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add Anthropic provider
fix: handle rate limiting in OpenAI
docs: update README with examples
refactor: extract tool base class
test: add provider factory tests
```

## Pull Request Process

1. Create a feature branch from `main`
2. Write tests for new functionality
3. Ensure all tests pass
4. Run linting and type checking
5. Update documentation if needed
6. Open a PR with a clear description

## Code Standards

- Type hints on all public functions
- Docstrings on public modules and functions
- One export per file where practical
- Prefer composition over inheritance
- Keep functions small and focused
