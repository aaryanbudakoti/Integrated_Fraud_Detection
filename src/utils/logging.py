"""
Shared logging setup.

Every pipeline stage (document, transaction, graph, rag, case orchestrator)
calls get_logger(__name__) and logs its own start/end so that a case run
produces a readable trace, e.g.:

    [INFO] document: loading model
    [INFO] document: running ELA
    [INFO] document: running inference
    [INFO] transaction: building graph
    [INFO] transaction: running fraud model
    [INFO] explainability: generating SHAP explanation
    [INFO] rag: retrieving regulatory evidence
    [INFO] case: generating investigation report

This is deliberately plain (stdlib logging, no external log aggregator)
because the target is a local, explainable, semester-scale prototype —
not a production observability stack.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from src.utils.config import get_env, resolve_path

_CONFIGURED = False


def _configure_root_logger() -> None:
    global _CONFIGURED
    if _CONFIGURED:
        return

    level_name = get_env("LOG_LEVEL", default="INFO")
    level = getattr(logging, str(level_name).upper(), logging.INFO)

    log_dir: Path = resolve_path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        fmt="[%(levelname)s] %(name)s: %(message)s",
    )

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(log_dir / "app.log", encoding="utf-8")
    file_handler.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(level)
    root.addHandler(stream_handler)
    root.addHandler(file_handler)

    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Get a module-level logger with consistent formatting."""
    _configure_root_logger()
    return logging.getLogger(name)
