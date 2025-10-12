"""
Logging utilities for the PC Performance Optimizer.

This module provides simple logging capabilities using standard Python logging,
with support for console and file output.

Educational Notes:
- Standard logging provides reliable logging without complex configuration
- This enables better debugging and monitoring of the optimizer
- The logger includes timestamps and log levels for clarity
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Any, Dict, Optional


def setup_logging(level: str = "INFO") -> None:
    """Set up logging configuration."""
    # Ensure logs directory exists
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # Create logger
    logger = logging.getLogger("pc_optimizer")
    logger.setLevel(getattr(logging, level.upper()))

    # Clear existing handlers
    logger.handlers.clear()

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level.upper()))
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # File handler
    file_handler = logging.handlers.RotatingFileHandler(
        log_dir / "optimizer.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
    )
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)


# Set up logging on import
setup_logging()


# Global logger instance
logger = logging.getLogger("pc_optimizer")


def _get_logger() -> Any:
    """Get the global logger instance."""
    return logger


class PerformanceTimer:
    """
    Context manager for timing operations and logging performance metrics.
    """

    def __init__(self, operation: str, logger: Optional[Any] = None):
        self.operation = operation
        self.logger = logger or _get_logger()
        self.start_time: Optional[float] = None

    def __enter__(self):
        import time
        self.start_time = time.perf_counter()
        self.logger.debug(f"Starting operation: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        import time
        if self.start_time is not None:
            duration = time.perf_counter() - self.start_time
            if exc_type is None:
                self.logger.info(
                    f"Operation completed: {self.operation} in {duration:.3f}s"
                )
            else:
                self.logger.error(
                    f"Operation failed: {self.operation} in {duration:.3f}s - {exc_val}"
                )


def log_function_call(func):
    """
    Decorator to log function calls.
    """
    def wrapper(*args, **kwargs):
        logger = _get_logger()
        func_name = func.__qualname__

        logger.debug(f"Function called: {func_name}")

        try:
            result = func(*args, **kwargs)
            logger.debug(f"Function completed: {func_name}")
            return result
        except Exception as e:
            logger.error(f"Function failed: {func_name} - {e}")
            raise

    return wrapper


def log_system_info() -> None:
    """Log basic system information."""
    import platform
    import psutil

    logger = _get_logger()
    logger.info(f"System: {platform.platform()}")
    logger.info(f"Python: {platform.python_version()}")
    logger.info(f"CPU Cores: {psutil.cpu_count()}")
    logger.info(f"Memory: {psutil.virtual_memory().total / (1024**3):.1f}GB")


def log_optimization_event(
    component: str,
    action: str,
    details: Optional[Dict[str, Any]] = None
) -> None:
    """Log optimization-related events."""
    logger = _get_logger()
    logger.info(f"Optimization event: {component} - {action}")


def log_error_with_context(
    error: Exception,
    context: Optional[Dict[str, Any]] = None,
    operation: Optional[str] = None,
) -> None:
    """Log errors with additional context."""
    logger = _get_logger()
    logger.error(f"Error in {operation or 'unknown'}: {error}")


def setup_console_logging(level: str = "INFO") -> None:
    """Set up console logging (already configured on import)."""
    setup_logging(level)