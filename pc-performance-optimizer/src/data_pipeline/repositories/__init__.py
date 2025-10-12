"""
Data Repositories Package

Contains data storage and retrieval components for system metrics.

Educational Notes:
- Repository pattern abstracts data access from business logic
- Different storage backends can be used (SQLite, PostgreSQL, etc.)
- Proper indexing ensures efficient time-series data queries
"""

from .sqlite_repository import SQLiteRepository

__all__ = ["SQLiteRepository"]