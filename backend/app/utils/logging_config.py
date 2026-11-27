"""Logging configuration for the application."""

import logging
import sys


def setup_logging() -> logging.Logger:
    """
    Configure application-wide logging.

    Returns:
        Configured root logger instance.
    """
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )

    logger = logging.getLogger("digit_ai")
    logger.setLevel(logging.INFO)
    return logger
