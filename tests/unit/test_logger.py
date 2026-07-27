import logging
import tempfile
from pathlib import Path

from ai_cli.infrastructure.logging.logger import setup_logger


def test_logger_creates_file():
    with tempfile.TemporaryDirectory() as tmp:
        log_dir = str(Path(tmp) / "logs")
        logger = setup_logger(name="test_logger_cleanup", level="DEBUG", log_dir=log_dir)
        logger.info("test message")

        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)

        log_path = Path(log_dir) / "ai_cli.log"
        assert log_path.exists()
        content = log_path.read_text(encoding="utf-8")
        assert "test message" in content
