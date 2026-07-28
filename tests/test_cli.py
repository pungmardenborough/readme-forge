from __future__ import annotations

from pathlib import Path

from readme_forge.cli import build_parser, main


def test_parser_accepts_repo_path() -> None:
    parser = build_parser()
    args = parser.parse_args(["/some/path"])
    assert args.repository_path == "/some/path"


def test_parser_defaults() -> None:
    parser = build_parser()
    args = parser.parse_args(["/repo"])
    assert args.provider == ""
    assert args.model is None
    assert args.output is None
    assert args.preview is False
    assert args.force is False
    assert args.language == "en"
    assert args.max_files == 500
    assert args.verbose is False


def test_parser_all_options() -> None:
    parser = build_parser()
    args = parser.parse_args([
        "/repo", "--provider", "openai", "--model", "gpt-4",
        "--output", "OUT.md", "--preview", "--force",
        "--language", "id", "--max-files", "100", "--verbose",
    ])
    assert args.repository_path == "/repo"
    assert args.provider == "openai"
    assert args.model == "gpt-4"
    assert args.output == "OUT.md"
    assert args.preview is True
    assert args.force is True
    assert args.language == "id"
    assert args.max_files == 100
    assert args.verbose is True


def test_main_no_provider_returns_error(temp_repo: Path) -> None:
    exit_code = main([str(temp_repo)])
    assert exit_code == 1


def test_main_version() -> None:
    try:
        main(["--version"])
    except SystemExit as e:
        assert e.code == 0
