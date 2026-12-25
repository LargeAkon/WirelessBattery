# -*- coding: utf-8 -*-
"""轻量轮转日志模块（仅用标准库 logging，不引入 hashlib）。"""
from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

from version import APP_NAME

_ROOT_NAME = "wirelessbattery"
_LOG_MAX_BYTES = 512 * 1024
_LOG_BACKUP_COUNT = 2
_initialized = False


def log_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / APP_NAME / "logs"


def log_path() -> Path:
    return log_dir() / "app.log"


def setup() -> logging.Logger:
    """幂等初始化应用日志；目录不可写时静默降级为 NullHandler。"""
    global _initialized
    logger = logging.getLogger(_ROOT_NAME)
    if _initialized:
        return logger
    _initialized = True
    logger.setLevel(logging.INFO)
    logger.propagate = False
    try:
        folder = log_dir()
        folder.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            folder / "app.log",
            maxBytes=_LOG_MAX_BYTES,
            backupCount=_LOG_BACKUP_COUNT,
            encoding="utf-8",
        )
        handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        ))
        logger.addHandler(handler)
    except Exception:
        logger.addHandler(logging.NullHandler())
    return logger


def get_logger(name: str = "app") -> logging.Logger:
    """获取子 logger。"""
    root = logging.getLogger(_ROOT_NAME)
    if not name or name == _ROOT_NAME:
        return root
    return root.getChild(name)
