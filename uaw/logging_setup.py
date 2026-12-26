"""Redacting rotating logging setup for the UAW CLI."""
from __future__ import annotations

import json
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from .config import config_directory, redact


class _SafeFormatter(logging.Formatter):
    def format(self, record):
        value = {"time": self.formatTime(record, self.datefmt), "level": record.levelname, "logger": record.name, "message": redact(record.getMessage())}
        for key in ("command", "transaction_id", "installation_id"):
            if hasattr(record, key): value[key] = redact(getattr(record, key))
        if record.exc_info: value["exception"] = redact(self.formatException(record.exc_info))
        return json.dumps(value, sort_keys=True, ensure_ascii=False)


def configure_logging(*, level="WARNING", structured=False, path=None):
    logger = logging.getLogger("uaw")
    logger.handlers.clear()
    logger.setLevel(getattr(logging, level, logging.WARNING))
    logger.propagate = False
    if path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(target, maxBytes=2 * 1024 * 1024, backupCount=3, encoding="utf-8")
    else:
        handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(_SafeFormatter() if structured else logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logger.addHandler(handler)
    return logger
