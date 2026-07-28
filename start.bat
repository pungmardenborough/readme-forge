@echo off
REM readme-forge Windows Start Script

if not exist ".venv" (
    echo Virtual environment not found. Run install.bat first.
    exit /b 1
)

call .venv\Scripts\activate.bat

if "%1"=="" (
    readme-forge --help
) else (
    readme-forge %*
)
