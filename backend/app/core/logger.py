"""
Centralized logger for the RaCoon backend.
Import `logger` anywhere — do not use print() in business logic.
"""

import logging
import sys

from app.core.config import settings


def _build_logger() -> logging.Logger:
    log = logging.getLogger("racoon")
    log.setLevel(logging.DEBUG if settings.debug else logging.INFO)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG if settings.debug else logging.INFO)

    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(fmt)

    if not log.handlers:
        log.addHandler(handler)

    return log


logger = _build_logger()
