from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

APPLICATION_LOG_FILE = "application.log"
APPLICATION_LOG_MAX_BYTES = 5 * 1024 * 1024
APPLICATION_LOG_BACKUP_COUNT = 3
_LOGGER_NAME = "protolink"
_configured_file: Path | None = None


def configure_application_logging(logs_dir: Path) -> Path:
    global _configured_file
    log_file = logs_dir / APPLICATION_LOG_FILE
    logger = logging.getLogger(_LOGGER_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if _configured_file == log_file and logger.handlers:
        return log_file

    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        try:
            handler.close()
        except Exception:
            pass

    log_file.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        log_file,
        maxBytes=APPLICATION_LOG_MAX_BYTES,
        backupCount=APPLICATION_LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    )
    logger.addHandler(handler)
    _configured_file = log_file
    return log_file


def get_application_logger(name: str = "") -> logging.Logger:
    suffix = f".{name}" if name else ""
    return logging.getLogger(f"{_LOGGER_NAME}{suffix}")
