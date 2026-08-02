#!/usr/bin/env python3
"""Structured Logger
Consistent logging across all english-literacy-1 components.

Usage:
    from nanny.logger import get_logger
    log = get_logger("tutor")
    log.info("Session started")
    log.warning("Fatigue detected")
    log.error("TTS engine not found")
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Optional

# Default log directory
LOG_DIR = Path.home() / ".local" / "share" / "english-literacy" / "logs"


class ColoredFormatter(logging.Formatter):
    """Terminal-friendly colored log formatter."""

    COLORS = {
        "DEBUG": "\033[36m",    # Cyan
        "INFO": "\033[32m",     # Green
        "WARNING": "\033[33m",  # Yellow
        "ERROR": "\033[31m",    # Red
        "CRITICAL": "\033[35m", # Magenta
    }
    RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        color = self.COLORS.get(record.levelname, "")
        reset = self.RESET
        # Shorten levelname
        level_short = record.levelname[0]
        msg = super().format(record)
        if sys.stdout.isatty():
            return f"{color}[{level_short}]{reset} {msg}"
        return f"[{level_short}] {msg}"


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    component: str = "english-literacy",
):
    """Configure root logging for all components."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger(component)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    root.handlers = []  # Clear existing

    # Console handler with colors
    console = logging.StreamHandler(sys.stdout)
    console.setLevel(getattr(logging, level.upper(), logging.INFO))
    console_fmt = ColoredFormatter(
        "%(asctime)s %(name)s %(message)s",
        datefmt="%H:%M:%S",
    )
    console.setFormatter(console_fmt)
    root.addHandler(console)

    # File handler (if requested)
    if log_file:
        file_path = Path(log_file)
        if not file_path.is_absolute():
            file_path = LOG_DIR / file_path
        fh = logging.FileHandler(file_path)
        fh.setLevel(logging.DEBUG)
        fh_fmt = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        fh.setFormatter(fh_fmt)
        root.addHandler(fh)


def get_logger(name: str) -> logging.Logger:
    """Get a logger for a specific component."""
    return logging.getLogger(f"english-literacy.{name}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Logger Test")
    parser.add_argument("--level", type=str, default="INFO")
    parser.add_argument("--file", type=str, help="Log file")
    args = parser.parse_args()

    setup_logging(level=args.level, log_file=args.file)
    log = get_logger("test")

    log.debug("Debug message")
    log.info("Info message")
    log.warning("Warning message")
    log.error("Error message")
    log.critical("Critical message")


if __name__ == "__main__":
    main()
