"""
Anomaly Detection for System Metrics

This module provides anomaly detection capabilities for system metrics data.

Educational Notes:
- Anomaly detection identifies unusual system behavior
- Statistical methods detect outliers in time-series data
- Z-score and IQR methods provide robust outlier detection
- Configurable sensitivity allows tuning for different environments
"""

import statistics
from typing import Dict, List, Any, Optional

import numpy as np
from src.utils.logging import logger


class AnomalyDetector:
    """
    Anomaly detection for system metrics.

    Educational Notes:
    - Anomaly detection identifies unusual system behavior
    - Statistical methods detect outliers in time-series data
    - Z-score and IQR methods provide robust outlier detection
    - Configurable sensitivity allows tuning for different environments
    """

    def __init__(self, sensitivity: float = 0.95):
        """
        Initialize the anomaly detector.

        Args:
            sensitivity: Sensitivity threshold (0.0 to 1.0, higher = more sensitive)
        """
        self.sensitivity = max(0.0, min(1.0, sensitivity))

    def detect_anomalies(self, snapshots: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect anomalies in system snapshots.

        Args:
            snapshots: List of system snapshot dictionaries

        Returns:
            List of anomaly dictionaries
        """
        if not snapshots:
            return []

        logger.debug("Detecting anomalies in snapshots", count=len(snapshots))

        try:
            anomalies = []

            # Detect CPU anomalies
            cpu_anomalies = self._detect_cpu_anomalies(snapshots)
            anomalies.extend(cpu_anomalies)

            # Detect memory anomalies
            memory_anomalies = self._detect_memory_anomalies(snapshots)
            anomalies.extend(memory_anomalies)

            # Detect system-wide anomalies
            system_anomalies = self._detect_system_anomalies(snapshots)
            anomalies.extend(system_anomalies)

            # Sort by severity
            anomalies.sort(key=lambda x: x.get("severity", 0), reverse=True)

            logger.debug("Anomaly detection completed", anomaly_count=len(anomalies))
            return anomalies

        except Exception as e:
            logger.error("Failed to detect anomalies", error=str(e))
            return []

    def _detect_cpu_anomalies(self, snapshots: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect CPU-related anomalies."""
        anomalies = []

        cpu_values = [s.get("cpu", {}).get("usage_percent", 0) for s in snapshots]

        if len(cpu_values) < 3:
            return anomalies

        # Calculate baseline statistics
        cpu_mean = statistics.mean(cpu_values)
        cpu_std = statistics.stdev(cpu_values)

        if cpu_std == 0:
            return anomalies

        # Z-score method for anomaly detection
        threshold = self._get_z_score_threshold()

        for i, snapshot in enumerate(snapshots):
            cpu_usage = snapshot.get("cpu", {}).get("usage_percent", 0)
            z_score = abs(cpu_usage - cpu_mean) / cpu_std

            if z_score > threshold:
                severity = min(1.0, z_score / 5.0)  # Scale severity

                anomalies.append({
                    "type": "cpu_anomaly",
                    "metric": "cpu_usage_percent",
                    "value": cpu_usage,
                    "expected_range": f"{cpu_mean - threshold * cpu_std:.1f} - {cpu_mean + threshold * cpu_std:.1f}",
                    "z_score": z_score,
                    "severity": severity,
                    "timestamp": snapshot.get("timestamp"),
                    "description": f"CPU usage ({cpu_usage:.1f}%) is unusually {'high' if cpu_usage > cpu_mean else 'low'}",
                })

        return anomalies

    def _detect_memory_anomalies(self, snapshots: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect memory-related anomalies."""
        anomalies = []

        memory_values = [s.get("memory", {}).get("percent_used", 0) for s in snapshots]

        if len(memory_values) < 3:
            return anomalies

        # Calculate baseline statistics
        memory_mean = statistics.mean(memory_values)
        memory_std = statistics.stdev(memory_values)

        if memory_std == 0:
            return anomalies

        # Z-score method for anomaly detection
        threshold = self._get_z_score_threshold()

        for i, snapshot in enumerate(snapshots):
            memory_usage = snapshot.get("memory", {}).get("percent_used", 0)
            z_score = abs(memory_usage - memory_mean) / memory_std

            if z_score > threshold:
                severity = min(1.0, z_score / 5.0)  # Scale severity

                anomalies.append({
                    "type": "memory_anomaly",
                    "metric": "memory_percent_used",
                    "value": memory_usage,
                    "expected_range": f"{memory_mean - threshold * memory_std:.1f} - {memory_mean + threshold * memory_std:.1f}",
                    "z_score": z_score,
                    "severity": severity,
                    "timestamp": snapshot.get("timestamp"),
                    "description": f"Memory usage ({memory_usage:.1f}%) is unusually {'high' if memory_usage > memory_mean else 'low'}",
                })

        return anomalies

    def _detect_system_anomalies(self, snapshots: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect system-wide anomalies."""
        anomalies = []

        if len(snapshots) < 2:
            return anomalies

        # Check for rapid changes (spikes)
        cpu_values = [s.get("cpu", {}).get("usage_percent", 0) for s in snapshots]
        memory_values = [s.get("memory", {}).get("percent_used", 0) for s in snapshots]

        # Detect sudden spikes
        for i in range(1, len(snapshots)):
            prev_cpu = cpu_values[i-1]
            curr_cpu = cpu_values[i]
            cpu_spike = curr_cpu - prev_cpu

            prev_memory = memory_values[i-1]
            curr_memory = memory_values[i]
            memory_spike = curr_memory - prev_memory

            # Significant spike detection
            if cpu_spike > 50 or memory_spike > 30:  # Thresholds for significant changes
                severity = min(1.0, max(cpu_spike / 100, memory_spike / 50))

                anomalies.append({
                    "type": "system_spike",
                    "metric": "rapid_change",
                    "value": max(cpu_spike, memory_spike),
                    "cpu_change": cpu_spike,
                    "memory_change": memory_spike,
                    "severity": severity,
                    "timestamp": snapshots[i].get("timestamp"),
                    "description": f"Sudden system change detected (CPU: {cpu_spike:+.1f}%, Memory: {memory_spike:+.1f}%)",
                })

        return anomalies

    def _get_z_score_threshold(self) -> float:
        """Get Z-score threshold based on sensitivity."""
        # Map sensitivity (0-1) to Z-score threshold (2.0-4.0)
        # Higher sensitivity = lower threshold (more anomalies detected)
        base_threshold = 3.0  # Standard 3-sigma rule
        sensitivity_range = 2.0  # Range from 2.0 to 4.0

        # Invert sensitivity: high sensitivity = low threshold
        threshold = base_threshold - (self.sensitivity * sensitivity_range)
        return max(1.5, min(4.0, threshold))  # Clamp between 1.5 and 4.0
