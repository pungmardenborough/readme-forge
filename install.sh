#!/usr/bin/env bash
set -euo pipefail

echo "Installing readme-forge..."

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

echo "Activating virtual environment..."
# shellcheck disable=SC1091
source .venv/bin/activate

echo "Installing package with dev dependencies..."
pip install -e ".[dev]"

echo ""
echo "Installation complete!"
echo "Run 'readme-forge --help' to get started."
