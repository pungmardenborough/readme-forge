from __future__ import annotations

import argparse
import sys
from pathlib import Path

from readme_forge import __version__
from readme_forge.config import load_settings
from readme_forge.domain.exceptions import ReadmeForgeError
from readme_forge.use_cases.generate_readme import GenerateReadmeRequest, GenerateReadmeUseCase
from readme_forge.utils.logging import get_logger, setup_logging

logger = get_logger("cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="readme-forge",
        description="AI-powered README generator for software repositories.",
        epilog="https://github.com/anomalyco/readme-forge",
    )
    parser.add_argument(
        "repository_path",
        type=str,
        help="Path to the local repository",
    )
    parser.add_argument(
        "--provider",
        type=str,
        choices=["gemini", "openai", "anthropic"],
        default="",
        help="LLM provider (overrides README_FORGE_PROVIDER)",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Model name (overrides README_FORGE_MODEL)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output file path (default: README.md)",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Print generated README to stdout without writing",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing output without confirmation",
    )
    parser.add_argument(
        "--language",
        type=str,
        choices=["en", "id"],
        default="en",
        help="Output language: en (English) or id (Indonesian)",
    )
    parser.add_argument(
        "--max-files",
        type=int,
        default=500,
        help="Maximum number of files to scan (default: 500)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose debug logging",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"readme-forge {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    setup_logging(verbose=args.verbose)

    try:
        settings = load_settings()
        use_case = GenerateReadmeUseCase(settings)
        request = GenerateReadmeRequest(
            repo_path=Path(args.repository_path),
            provider=args.provider,
            model=args.model,
            output=Path(args.output) if args.output else None,
            preview=args.preview,
            force=args.force,
            language=args.language,
            max_files=args.max_files,
        )
        result = use_case.execute(request)
        if not args.preview:
            logger.info(
                "README generated successfully via %s (%s) — %d sections",
                result.provider,
                result.model,
                len(result.sections),
            )
        return 0
    except ReadmeForgeError as e:
        logger.error(str(e))
        return 1
    except Exception as e:
        logger.exception("Unexpected error: %s", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
