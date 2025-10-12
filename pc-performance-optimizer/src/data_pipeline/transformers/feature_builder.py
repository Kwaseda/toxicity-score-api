"""
Feature Engineering for System Metrics

This module provides feature engineering capabilities for system metrics data.

Educational Notes:
- Feature engineering transforms raw data into meaningful features
- Statistical features help identify patterns and anomalies
- Time-series features capture temporal dependencies
- Domain knowledge guides feature selection for optimization
"""

import statistics
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

import numpy as np
from src.utils.logging import logger


class FeatureBuilder:
    """
    Feature engineering for system metrics data.

    Educational Notes:
    - Feature engineering transforms raw metrics into actionable insights
    - Statistical features help identify system behavior patterns
    - Time-series features capture trends and seasonality
    - Feature selection is crucial for optimization effectiveness
    """

    def build_features(self, snapshots: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Build features from system snapshots.

        Args:
            snapshots: List of system snapshot dictionaries

        Returns:
            Dictionary of engineered features
        """
        if not snapshots:
            return {}

        logger.debug("Building features from snapshots", count=len(snapshots))

        try:
            features = {}

            # Basic statistical features
            features.update(self._build_statistical_features(snapshots))

            # Time-series features
            features.update(self._build_time_series_features(snapshots))

            # System-specific features
            features.update(self._build_system_features(snapshots))

            # Performance indicators
            features.update(self._build_performance_indicators(snapshots))

            logger.debug("Features built successfully", feature_count=len(features))
            return features

        except Exception as e:
            logger.error("Failed to build features", error=str(e))
            return {}

    def _build_statistical_features(self, snapshots: List[Dict[str, Any]]) -> Dict[str, float]:
        """Build basic statistical features."""
        features = {}

        # CPU features
        cpu_usage_values = [s.get("cpu", {}).get("usage_percent", 0) for s in snapshots]
        if cpu_usage_values:
            features["cpu_usage_mean"] = statistics.mean(cpu_usage_values)
            features["cpu_usage_std"] = statistics.stdev(cpu_usage_values) if len(cpu_usage_values) > 1 else 0
            features["cpu_usage_max"] = max(cpu_usage_values)
            features["cpu_usage_min"] = min(cpu_usage_values)
            features["cpu_usage_median"] = statistics.median(cpu_usage_values)

        # Memory features
        memory_usage_values = [s.get("memory", {}).get("percent_used", 0) for s in snapshots]
        if memory_usage_values:
            features["memory_usage_mean"] = statistics.mean(memory_usage_values)
            features["memory_usage_std"] = statistics.stdev(memory_usage_values) if len(memory_usage_values) > 1 else 0
            features["memory_usage_max"] = max(memory_usage_values)
            features["memory_usage_min"] = min(memory_usage_values)
            features["memory_usage_median"] = statistics.median(memory_usage_values)

        # Process count features
        process_counts = [s.get("process", {}).get("total_processes", 0) for s in snapshots]
        if process_counts:
            features["process_count_mean"] = statistics.mean(process_counts)
            features["process_count_max"] = max(process_counts)
            features["process_count_min"] = min(process_counts)

        return features

    def _build_time_series_features(self, snapshots: List[Dict[str, Any]]) -> Dict[str, float]:
        """Build time-series features."""
        features = {}

        if len(snapshots) < 2:
            return features

        # Sort snapshots by timestamp
        sorted_snapshots = sorted(snapshots, key=lambda x: x.get("timestamp", ""))

        # CPU trend features
        cpu_values = [s.get("cpu", {}).get("usage_percent", 0) for s in sorted_snapshots]
        if len(cpu_values) >= 3:
            # Simple linear trend
            features["cpu_trend_slope"] = self._calculate_trend_slope(cpu_values)

            # Volatility (coefficient of variation)
            cpu_mean = statistics.mean(cpu_values)
            cpu_std = statistics.stdev(cpu_values)
            features["cpu_volatility"] = cpu_std / cpu_mean if cpu_mean > 0 else 0

        # Memory trend features
        memory_values = [s.get("memory", {}).get("percent_used", 0) for s in sorted_snapshots]
        if len(memory_values) >= 3:
            features["memory_trend_slope"] = self._calculate_trend_slope(memory_values)

            memory_mean = statistics.mean(memory_values)
            memory_std = statistics.stdev(memory_values)
            features["memory_volatility"] = memory_std / memory_mean if memory_mean > 0 else 0

        return features

    def _build_system_features(self, snapshots: List[Dict[str, Any]]) -> Dict[str, float]:
        """Build system-specific features."""
        features = {}

        # Average system load
        if snapshots:
            avg_cpu = statistics.mean([s.get("cpu", {}).get("usage_percent", 0) for s in snapshots])
            avg_memory = statistics.mean([s.get("memory", {}).get("percent_used", 0) for s in snapshots])

            # Combined system load indicator
            features["system_load_combined"] = (avg_cpu + avg_memory) / 2

            # System stress indicator (both high CPU and memory)
            high_cpu_snapshots = sum(1 for s in snapshots if s.get("cpu", {}).get("usage_percent", 0) > 80)
            high_memory_snapshots = sum(1 for s in snapshots if s.get("memory", {}).get("percent_used", 0) > 80)

            features["system_stress_ratio"] = (high_cpu_snapshots + high_memory_snapshots) / len(snapshots)

        # Process efficiency indicators
        if snapshots:
            total_processes = [s.get("process", {}).get("total_processes", 0) for s in snapshots]
            avg_cpu_per_process = []

            for snapshot in snapshots:
                cpu_usage = snapshot.get("cpu", {}).get("usage_percent", 0)
                process_count = snapshot.get("process", {}).get("total_processes", 1)
                avg_cpu_per_process.append(cpu_usage / process_count)

            if avg_cpu_per_process:
                features["avg_cpu_per_process"] = statistics.mean(avg_cpu_per_process)

        return features

    def _build_performance_indicators(self, snapshots: List[Dict[str, Any]]) -> Dict[str, float]:
        """Build performance indicator features."""
        features = {}

        if not snapshots:
            return features

        # System responsiveness indicators
        cpu_usage_values = [s.get("cpu", {}).get("usage_percent", 0) for s in snapshots]
        memory_usage_values = [s.get("memory", {}).get("percent_used", 0) for s in snapshots]

        # High utilization periods
        high_cpu_periods = sum(1 for cpu in cpu_usage_values if cpu > 90)
        high_memory_periods = sum(1 for mem in memory_usage_values if mem > 90)

        features["high_cpu_periods_ratio"] = high_cpu_periods / len(snapshots)
        features["high_memory_periods_ratio"] = high_memory_periods / len(snapshots)

        # System balance indicator (CPU vs Memory usage correlation)
        if len(cpu_usage_values) > 1 and len(memory_usage_values) > 1:
            correlation = np.corrcoef(cpu_usage_values, memory_usage_values)[0, 1]
            features["cpu_memory_correlation"] = correlation if not np.isnan(correlation) else 0

        return features

    def _calculate_trend_slope(self, values: List[float]) -> float:
        """Calculate simple linear trend slope."""
        if len(values) < 2:
            return 0.0

        x = list(range(len(values)))
        try:
            slope = np.polyfit(x, values, 1)[0]
            return float(slope)
        except Exception:
            return 0.0
