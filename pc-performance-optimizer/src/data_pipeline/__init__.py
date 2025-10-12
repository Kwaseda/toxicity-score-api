"""
Data Pipeline Package

Handles data collection, transformation, and storage for the optimizer.

Educational Notes:
- ETL (Extract, Transform, Load) pattern for data processing
- Separation of concerns between collection, transformation, and storage
"""

from .collectors import SystemMetricsCollector, SystemSnapshot, collect_system_metrics
from .repositories import SQLiteRepository
from .transformers import FeatureBuilder, AnomalyDetector

__all__ = [
    "SystemMetricsCollector",
    "SystemSnapshot",
    "collect_system_metrics",
    "SQLiteRepository",
    "FeatureBuilder",
    "AnomalyDetector"
]