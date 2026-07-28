# Contributing

## Development Setup

```bash
git clone https://github.com/anomalyco/readme-forge.git
cd readme-forge
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest
```

## Code Style

```bash
ruff check .
ruff format --check .
```

## Type Checking

```bash
mypy src
```

## Pull Request Process

1. Ensure tests pass and coverage is maintained
2. Run ruff and mypy with no errors
3. Update CHANGELOG.md if adding features
4. Keep changes focused — one feature per PR
