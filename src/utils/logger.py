"""Colorful logger configuration using loguru."""

import os
import sys
from pathlib import Path
from typing import Dict, Any

from loguru import logger


def setup_logger() -> None:
    """Setup loguru logger with colorful format and proper configuration."""
    # Remove default handler
    logger.remove()

    # Get log level from environment variable (default: INFO)
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()

    # Define colorful format for console output
    console_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    # Add console handler with colors
    logger.add(
        sys.stdout,
        format=console_format,
        level=log_level,
        colorize=True,
        backtrace=True,
        diagnose=True,
    )

    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # Add file handler for persistent logging (JSON format for production)
    logger.add(
        logs_dir / "app.log",
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level} | {name}:{function}:{line} | {message}",
        level="DEBUG",
        rotation="00:00",  # Rotate daily at midnight
        retention="30 days",  # Keep logs for 30 days
        compression="zip",  # Compress old logs
        backtrace=True,
        diagnose=True,
    )

    # Add structured JSON logging for production environment
    if os.getenv("ENVIRONMENT") == "production":
        logger.add(
            logs_dir / "app.json",
            format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level} | {name}:{function}:{line} | {message}",
            level="INFO",
            rotation="100 MB",  # Rotate when file reaches 100MB
            retention="30 days",
            compression="zip",
            serialize=True,  # Output in JSON format
        )


def get_logger(name: str) -> "logger":
    """Get a logger instance for the given module name.

    Args:
        name: Usually __name__ of the calling module

    Returns:
        Logger instance with colorful formatting

    Example:
        >>> from src.utils.logger import get_logger
        >>> logger = get_logger(__name__)
        >>> logger.info("Processing started", user_id=123)
        >>> logger.error("Failed to process", error="timeout", retry_count=3)
    """
    return logger.bind(name=name)


def log_function_entry(func_name: str, **kwargs: Any) -> None:
    """Log function entry with parameters.

    Args:
        func_name: Name of the function being entered
        **kwargs: Function parameters to log
    """
    params = ", ".join(f"{k}={v}" for k, v in kwargs.items())
    logger.debug(f"🔍 Entering {func_name}({params})")


def log_function_exit(func_name: str, result: Any = None) -> None:
    """Log function exit with result.

    Args:
        func_name: Name of the function being exited
        result: Return value to log (optional)
    """
    if result is not None:
        logger.debug(f"✅ Exiting {func_name} -> {result}")
    else:
        logger.debug(f"✅ Exiting {func_name}")


def log_error_with_context(error: Exception, context: Dict[str, Any]) -> None:
    """Log error with additional context information.

    Args:
        error: Exception that occurred
        context: Additional context information
    """
    logger.error(
        f"❌ Error occurred: {type(error).__name__}: {str(error)}",
        error_type=type(error).__name__,
        error_message=str(error),
        **context
    )