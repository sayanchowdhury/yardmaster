"""Logging utilities for Yardmaster"""

from __future__ import annotations

import logging
from typing import Optional


def setup_logger(level: str = "INFO", name: str = "yardmaster", fmt: Optional[str] = None) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        return logger

    handler = logging.StreamHandler()
    handler.setLevel(level)
    formatter = logging.Formatter(fmt or "%(levelname)s - %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger
