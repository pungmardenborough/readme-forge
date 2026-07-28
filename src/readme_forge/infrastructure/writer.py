from __future__ import annotations

import shutil
from pathlib import Path

from readme_forge.domain.exceptions import WriterError
from readme_forge.utils.logging import get_logger

logger = get_logger("writer")


def write_readme(
    markdown: str,
    output: Path,
    force: bool = False,
    preview: bool = False,
) -> str:
    if preview:
        print(markdown)
        return markdown

    output = output.resolve()

    if output.exists():
        if not force:
            msg = (
                f"Output file already exists: {output}\n"
                f"Use --force to overwrite, or specify a different --output path."
            )
            raise WriterError(msg)
        backup = output.with_suffix(output.suffix + ".bak")
        if backup.exists():
            backup.unlink()
        try:
            shutil.copy2(str(output), str(backup))
            logger.info("Backup created: %s", backup)
        except OSError as e:
            raise WriterError(f"Failed to create backup: {e}") from e

    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(markdown, encoding="utf-8")
        logger.info("README written to: %s", output)
    except OSError as e:
        raise WriterError(f"Failed to write output: {e}") from e

    return markdown
