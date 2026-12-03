import logging

from protolink.core.app_logging import configure_application_logging, get_application_logger


def test_application_logging_writes_to_workspace_logs(tmp_path) -> None:
    log_file = configure_application_logging(tmp_path)
    logger = get_application_logger("test")
    logger.info("diagnostic smoke")
    for handler in logging.getLogger("protolink").handlers:
        handler.flush()

    text = log_file.read_text(encoding="utf-8")

    assert "diagnostic smoke" in text
    assert "INFO" in text
