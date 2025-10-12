"""
System Metrics Collector

This module provides comprehensive system metrics collection for Windows systems.

Educational Notes:
- System monitoring is the foundation of performance optimization
- psutil provides cross-platform system and process monitoring
- Real-time metrics enable dynamic optimization decisions
- Windows-specific APIs provide detailed system information
"""

import platform
import time
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime

import psutil

from src.utils.logging import logger


@dataclass
class CPUMetrics:
    """CPU performance metrics."""

    usage_percent: float
    core_count: int
    frequency_mhz: float
    load_average: tuple = field(default_factory=tuple)


@dataclass
class MemoryMetrics:
    """Memory usage metrics."""

    percent_used: float
    total_bytes: int
    available_bytes: int
    used_bytes: int


@dataclass
class DiskMetrics:
    """Disk usage metrics."""

    partitions: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class NetworkMetrics:
    """Network usage metrics."""

    interfaces: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class ProcessMetrics:
    """Process information metrics."""

    total_processes: int
    top_cpu_processes: List[Dict[str, Any]] = field(default_factory=list)
    top_memory_processes: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class SystemSnapshot:
    """Complete system state snapshot."""

    timestamp: datetime
    cpu: CPUMetrics
    memory: MemoryMetrics
    disk: DiskMetrics
    network: NetworkMetrics
    process: ProcessMetrics

    def to_dict(self) -> Dict[str, Any]:
        """Convert snapshot to dictionary for serialization."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "cpu": {
                "usage_percent": self.cpu.usage_percent,
                "core_count": self.cpu.core_count,
                "frequency_mhz": self.cpu.frequency_mhz,
                "load_average": self.cpu.load_average,
            },
            "memory": {
                "percent_used": self.memory.percent_used,
                "total_bytes": self.memory.total_bytes,
                "available_bytes": self.memory.available_bytes,
                "used_bytes": self.memory.used_bytes,
            },
            "disk": {
                "partitions": self.disk.partitions,
            },
            "network": {
                "interfaces": self.network.interfaces,
            },
            "process": {
                "total_processes": self.process.total_processes,
                "top_cpu_processes": self.process.top_cpu_processes,
                "top_memory_processes": self.process.top_memory_processes,
            },
        }


class SystemMetricsCollector:
    """
    Comprehensive system metrics collector for Windows.

    Educational Notes:
    - Real-time system monitoring enables intelligent optimization
    - psutil provides cross-platform system metrics
    - Windows-specific APIs offer detailed performance data
    - Efficient collection minimizes system impact
    """

    def __init__(self, interval_seconds: float = 1.0):
        """
        Initialize the metrics collector.

        Args:
            interval_seconds: Time interval for metrics collection
        """
        self.interval_seconds = interval_seconds
        self._last_collection: Optional[float] = None

    def collect_snapshot(self) -> SystemSnapshot:
        """
        Collect a complete system snapshot.

        Returns:
            SystemSnapshot with current system state
        """
        logger.debug("Collecting system metrics snapshot")

        # Respect collection interval to avoid excessive system load
        current_time = time.time()
        if (self._last_collection and
            current_time - self._last_collection < self.interval_seconds):
            logger.debug("Skipping collection due to interval restriction")
            # Return cached snapshot if available, otherwise collect anyway
            pass

        self._last_collection = current_time

        try:
            # Collect CPU metrics
            cpu_metrics = self._collect_cpu_metrics()

            # Collect memory metrics
            memory_metrics = self._collect_memory_metrics()

            # Collect disk metrics
            disk_metrics = self._collect_disk_metrics()

            # Collect network metrics
            network_metrics = self._collect_network_metrics()

            # Collect process metrics
            process_metrics = self._collect_process_metrics()

            snapshot = SystemSnapshot(
                timestamp=datetime.now(),
                cpu=cpu_metrics,
                memory=memory_metrics,
                disk=disk_metrics,
                network=network_metrics,
                process=process_metrics,
            )

            logger.debug("System metrics snapshot collected successfully")
            return snapshot

        except Exception as e:
            logger.error("Failed to collect system metrics", error=str(e))
            raise

    def _collect_cpu_metrics(self) -> CPUMetrics:
        """Collect CPU performance metrics."""
        try:
            # Get CPU usage percentage
            cpu_percent = psutil.cpu_percent(interval=0.1)

            # Get CPU count
            cpu_count = psutil.cpu_count() or 1

            # Get CPU frequency
            cpu_freq = psutil.cpu_freq()
            frequency_mhz = cpu_freq.current if cpu_freq else 0.0

            # Get load average (Windows doesn't have traditional load average)
            load_avg = (cpu_percent / 100.0, cpu_percent / 100.0, cpu_percent / 100.0)

            return CPUMetrics(
                usage_percent=cpu_percent,
                core_count=cpu_count,
                frequency_mhz=frequency_mhz,
                load_average=load_avg,
            )

        except Exception as e:
            logger.error("Failed to collect CPU metrics", error=str(e))
            # Return safe defaults
            return CPUMetrics(
                usage_percent=0.0,
                core_count=1,
                frequency_mhz=0.0,
                load_average=(0.0, 0.0, 0.0),
            )

    def _collect_memory_metrics(self) -> MemoryMetrics:
        """Collect memory usage metrics."""
        try:
            memory = psutil.virtual_memory()

            return MemoryMetrics(
                percent_used=memory.percent,
                total_bytes=memory.total,
                available_bytes=memory.available,
                used_bytes=memory.used,
            )

        except Exception as e:
            logger.error("Failed to collect memory metrics", error=str(e))
            # Return safe defaults
            return MemoryMetrics(
                percent_used=0.0,
                total_bytes=0,
                available_bytes=0,
                used_bytes=0,
            )

    def _collect_disk_metrics(self) -> DiskMetrics:
        """Collect disk usage metrics."""
        try:
            partitions = {}
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    partitions[partition.device] = {
                        "mountpoint": partition.mountpoint,
                        "fstype": partition.fstype,
                        "total_bytes": usage.total,
                        "used_bytes": usage.used,
                        "free_bytes": usage.free,
                        "percent_used": usage.percent,
                    }
                except (PermissionError, OSError):
                    # Skip inaccessible partitions
                    continue

            return DiskMetrics(partitions=partitions)

        except Exception as e:
            logger.error("Failed to collect disk metrics", error=str(e))
            return DiskMetrics()

    def _collect_network_metrics(self) -> NetworkMetrics:
        """Collect network usage metrics."""
        try:
            interfaces = {}
            for interface_name, interface_stats in psutil.net_if_addrs().items():
                interfaces[interface_name] = {
                    "addresses": [str(addr) for addr in interface_stats],
                }

            return NetworkMetrics(interfaces=interfaces)

        except Exception as e:
            logger.error("Failed to collect network metrics", error=str(e))
            return NetworkMetrics()

    def _collect_process_metrics(self) -> ProcessMetrics:
        """Collect process information metrics."""
        try:
            # Get all processes
            processes = list(psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']))

            # Get top CPU processes
            cpu_processes = []
            for proc in processes[:10]:  # Top 10
                try:
                    cpu_processes.append({
                        "pid": proc.info['pid'],
                        "name": proc.info['name'] or "Unknown",
                        "cpu_percent": proc.info.get('cpu_percent', 0.0),
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Sort by CPU usage
            cpu_processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            top_cpu_processes = cpu_processes[:5]

            # Get top memory processes
            memory_processes = []
            for proc in processes[:10]:
                try:
                    memory_processes.append({
                        "pid": proc.info['pid'],
                        "name": proc.info['name'] or "Unknown",
                        "memory_percent": proc.info.get('memory_percent', 0.0),
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Sort by memory usage
            memory_processes.sort(key=lambda x: x['memory_percent'], reverse=True)
            top_memory_processes = memory_processes[:5]

            return ProcessMetrics(
                total_processes=len(processes),
                top_cpu_processes=top_cpu_processes,
                top_memory_processes=top_memory_processes,
            )

        except Exception as e:
            logger.error("Failed to collect process metrics", error=str(e))
            return ProcessMetrics(total_processes=0)


# Convenience function for quick metrics collection
def collect_system_metrics() -> SystemSnapshot:
    """
    Convenience function for quick system metrics collection.

    Returns:
        Current system snapshot
    """
    collector = SystemMetricsCollector()
    return collector.collect_snapshot()
