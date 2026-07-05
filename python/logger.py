"""
Application-wide logging configuration for SupplyChainX.

Provides a single `get_logger` factory that attaches a console handler
and a rotating file handler to every module logger, avoiding duplicate
handlers when the pipeline is re-run within the same process (e.g. in
notebooks or test suites).
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from config import (
    LOG_BACKUP_COUNT,
    LOG_DATE_FORMAT,
    LOG_FILE,
    LOG_FORMAT,
    LOG_LEVEL,
    LOG_MAX_BYTES,
    REPORTS_DIR,
)

_CONFIGURED_LOGGERS: set[str] = set()


def get_logger(name: str = "SupplyChainX") -> logging.Logger:
    """
    Return a configured logger for the given module name.

    The first call sets up console + rotating-file handlers; subsequent
    calls reuse the same handlers instead of duplicating log lines.

    Parameters
    ----------
    name:
        Logical name of the logger, typically the module or component name.

    Returns
    -------
    logging.Logger
        A ready-to-use logger instance.
    """
    logger = logging.getLogger(name)

    if name in _CONFIGURED_LOGGERS:
        return logger

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    logger.setLevel(LOG_LEVEL)
    logger.propagate = False

    formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=LOG_MAX_BYTES,
        backupCount=LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    _CONFIGURED_LOGGERS.add(name)
    return logger


# Default module-level logger kept for backward compatibility with modules
# that historically did `from logger import logger`.
logger = get_logger()
