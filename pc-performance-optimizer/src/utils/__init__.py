"""
Utilities Package

Contains utility functions and helpers used throughout the application.

Educational Notes:
- Utility modules provide reusable functionality
- Common patterns like logging and configuration are centralized here
"""

from .logging import PerformanceTimer, logger, _get_logger
from .config import ConfigManager, Settings, get_settings

__all__ = [
    "PerformanceTimer",
    "logger",
    "_get_logger",
    "ConfigManager",
    "Settings",
    "get_settings",
]