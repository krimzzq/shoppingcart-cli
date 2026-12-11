"""Настройка журнала корзины."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER_NAME = "shoppingcartcli"


class _FileFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return super().format(record).replace("\r", r"\r").replace("\n", r"\n")


def close_logging(logger: logging.Logger) -> None:
    """Отсоединяет и закрывает обработчики журнала."""
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()


def setup_logging(
    log_file: Path, verbose: bool = False, *, logger_name: str = LOGGER_NAME,
) -> logging.Logger:
    """Настраивает консоль и UTF-8-журнал с дозаписью и ротацией."""
    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        log_file, mode="a", encoding="utf-8", errors="backslashreplace",
        maxBytes=1_048_576, backupCount=3,
    )
    console_handler = logging.StreamHandler()
    pattern = "[%(asctime)s] [%(levelname)s] %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    console_handler.setLevel(logging.DEBUG if verbose else logging.INFO)
    console_handler.setFormatter(logging.Formatter(pattern, date_format))
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(_FileFormatter(pattern, date_format))

    logger = logging.getLogger(logger_name)
    close_logging(logger)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger
