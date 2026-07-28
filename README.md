# readme-forge

AI-powered README generator for software repositories.

Analyzes your local repository and generates a professional `README.md` based only on features and configuration actually present in the project.

## Installation

```bash
pip install readme-forge
```

Or from source:

```bash
git clone https://github.com/anomalyco/readme-forge.git
cd readme-forge
pip install -e .
```

For LLM provider support, install extras:

```bash
pip install readme-forge[gemini]    # Google Gemini
pip install readme-forge[openai]    # OpenAI
pip install readme-forge[anthropic] # Anthropic
pip install readme-forge[all]       # All providers
```

## Usage

```bash
# Set your API key
export GEMINI_API_KEY="your-key"

# Generate a README
readme-forge /path/to/repository

# With options
readme-forge /path/to/repo --provider openai --model gpt-4o --output README.md --force
```

## Options

| Option | Description |
|--------|-------------|
| `--provider` | LLM provider: `gemini`, `openai`, `anthropic` |
| `--model` | Model name (provider-dependent) |
| `--output` | Output file path (default: `README.md`) |
| `--preview` | Print to stdout without writing |
| `--force` | Overwrite existing README without confirmation |
| `--language` | Output language: `en` or `id` |
| `--max-files` | Max files to scan (default: 500) |
| `--verbose` | Enable debug logging |

## Configuration

Set via environment variables:

- `GEMINI_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`
- `README_FORGE_PROVIDER` — default provider
- `README_FORGE_MODEL` — default model
- `README_FORGE_LANGUAGE` — default language

## How It Works

1. **Scan** — walks repository files respecting `.gitignore`
2. **Analyze** — detects languages, frameworks, package managers, entry points, test commands, Docker, CI, env vars, license
3. **Generate** — builds a prompt with only evidence-backed data and sends to the LLM
4. **Write** — writes the README with backup and safety checks

## License

MIT
