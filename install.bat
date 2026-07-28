@echo off
REM readme-forge Windows Install Script

echo Installing readme-forge...

if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo Installing package with dev dependencies...
pip install -e ".[dev]"

echo.
echo Installation complete!
echo Run 'readme-forge --help' to get started.
echo Or use start.bat to launch.
