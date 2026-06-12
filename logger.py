"""Central loguru configuration: file sink to logs/ and colored console sink."""

import sys
from pathlib import Path

from loguru import logger

# Remove default handler so we control all sinks
logger.remove()

# Ensure logs directory exists at project root
logs_dir = Path(__file__).resolve().parent / "logs"
logs_dir.mkdir(exist_ok=True)

# File sink: plain text, rotation and retention
logger.add(
    logs_dir / "multiagent-youtube_{time:YYYY-MM-DD}.log",
    rotation="10 MB",
    retention="7 days",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
    level="DEBUG",
)

# Console sink: colored by level (stderr)
logger.add(
    sys.stderr,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
    level="DEBUG",
    colorize=True,
)

__all__ = ["logger"]
