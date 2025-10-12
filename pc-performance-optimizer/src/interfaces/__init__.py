"""
Interfaces Package

Contains user interfaces including CLI, API, and scheduler components.

Educational Notes:
- Multiple interfaces allow different ways to interact with the optimizer
- CLI for direct control, API for integration, scheduler for automation
"""

from .cli import cli

__all__ = ["cli"]