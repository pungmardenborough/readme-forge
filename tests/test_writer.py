from __future__ import annotations

from pathlib import Path

import pytest

from readme_forge.infrastructure.writer import write_readme


def test_write_readme_creates_file(temp_repo: Path) -> None:
    out = temp_repo / "OUTPUT.md"
    result = write_readme("# Hello", output=out, force=True)
    assert result == "# Hello"
    assert out.read_text(encoding="utf-8") == "# Hello"


def test_write_readme_preview_does_not_write(temp_repo: Path) -> None:
    out = temp_repo / "OUTPUT.md"
    result = write_readme("# Preview", output=out, preview=True)
    assert result == "# Preview"
    assert not out.exists()


def test_write_readme_backup_on_force(temp_repo: Path) -> None:
    readme = temp_repo / "README.md"
    readme.write_text("# Original")
    result = write_readme("# Updated", output=readme, force=True)
    assert result == "# Updated"
    assert readme.read_text(encoding="utf-8") == "# Updated"
    backup = readme.with_suffix(readme.suffix + ".bak")
    assert backup.exists()
    assert backup.read_text(encoding="utf-8") == "# Original"


def test_write_readme_no_force_raises(temp_repo: Path) -> None:
    readme = temp_repo / "README.md"
    readme.write_text("# Existing")
    with pytest.raises(Exception, match="--force"):
        write_readme("# New", output=readme, force=False)
