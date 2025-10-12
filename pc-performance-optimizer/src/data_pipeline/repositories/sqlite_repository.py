"""
SQLite Repository for System Metrics Storage

This module provides data persistence for system metrics using SQLite.

Educational Notes:
- SQLite provides lightweight, serverless database storage
- SQLAlchemy ORM enables type-safe database operations
- Repository pattern separates data access from business logic
- Proper indexing ensures efficient querying of time-series data
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from src.utils.logging import logger

Base = declarative_base()


class SystemSnapshotModel(Base):
    """SQLAlchemy model for system snapshots."""

    __tablename__ = "system_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    cpu_usage_percent = Column(Float, nullable=False)
    cpu_core_count = Column(Integer, nullable=False)
    cpu_frequency_mhz = Column(Float, nullable=False)
    memory_percent_used = Column(Float, nullable=False)
    memory_total_bytes = Column(Integer, nullable=False)
    memory_available_bytes = Column(Integer, nullable=False)
    memory_used_bytes = Column(Integer, nullable=False)
    total_processes = Column(Integer, nullable=False)
    disk_partitions = Column(Text, nullable=False)  # JSON string
    network_interfaces = Column(Text, nullable=False)  # JSON string
    top_cpu_processes = Column(Text, nullable=False)  # JSON string
    top_memory_processes = Column(Text, nullable=False)  # JSON string

    def __repr__(self):
        return f"<SystemSnapshot(id={self.id}, timestamp={self.timestamp})>"


class SQLiteRepository:
    """
    SQLite-based repository for system metrics storage.

    Educational Notes:
    - Repository pattern abstracts data access logic
    - SQLAlchemy provides ORM capabilities for type safety
    - Connection pooling ensures efficient database operations
    - Proper indexing enables fast time-series queries
    """

    def __init__(self, database_url: str = "sqlite:///data/optimizer.db"):
        """
        Initialize the repository.

        Args:
            database_url: Database connection URL or simple file path
        """
        # Handle simple file paths
        if not database_url.startswith('sqlite:'):
            database_url = f'sqlite:///{database_url}'
        
        self.database_url = database_url
        self.engine = create_engine(
            database_url,
            pool_pre_ping=True,
            pool_recycle=300,  # Recycle connections every 5 minutes
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

        # Create tables if they don't exist
        self._create_tables()

    def _create_tables(self) -> None:
        """Create database tables if they don't exist."""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create database tables - Error: {str(e)}")
            raise

    def save_snapshot(self, snapshot_data: Dict[str, Any]) -> int:
        """
        Save a system snapshot to the database.

        Args:
            snapshot_data: Dictionary containing snapshot data

        Returns:
            ID of the saved snapshot
        """
        try:
            with self.SessionLocal() as session:
                # Parse timestamp
                timestamp_str = snapshot_data.get("timestamp", "")
                try:
                    timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                except ValueError:
                    timestamp = datetime.now()

                # Extract CPU data
                cpu_data = snapshot_data.get("cpu", {})
                cpu_usage = cpu_data.get("usage_percent", 0.0)
                cpu_cores = cpu_data.get("core_count", 1)
                cpu_freq = cpu_data.get("frequency_mhz", 0.0)

                # Extract memory data
                memory_data = snapshot_data.get("memory", {})
                memory_percent = memory_data.get("percent_used", 0.0)
                memory_total = memory_data.get("total_bytes", 0)
                memory_available = memory_data.get("available_bytes", 0)
                memory_used = memory_data.get("used_bytes", 0)

                # Extract process data
                process_data = snapshot_data.get("process", {})
                total_processes = process_data.get("total_processes", 0)

                # Extract disk data
                disk_data = snapshot_data.get("disk", {})
                disk_partitions = json.dumps(disk_data.get("partitions", {}))

                # Extract network data
                network_data = snapshot_data.get("network", {})
                network_interfaces = json.dumps(network_data.get("interfaces", {}))

                # Extract top processes
                top_cpu_processes = json.dumps(process_data.get("top_cpu_processes", []))
                top_memory_processes = json.dumps(process_data.get("top_memory_processes", []))

                # Create database record
                db_snapshot = SystemSnapshotModel(
                    timestamp=timestamp,
                    cpu_usage_percent=cpu_usage,
                    cpu_core_count=cpu_cores,
                    cpu_frequency_mhz=cpu_freq,
                    memory_percent_used=memory_percent,
                    memory_total_bytes=memory_total,
                    memory_available_bytes=memory_available,
                    memory_used_bytes=memory_used,
                    total_processes=total_processes,
                    disk_partitions=disk_partitions,
                    network_interfaces=network_interfaces,
                    top_cpu_processes=top_cpu_processes,
                    top_memory_processes=top_memory_processes,
                )

                session.add(db_snapshot)
                session.commit()
                session.refresh(db_snapshot)

                logger.debug(f"Snapshot saved to database - ID: {db_snapshot.id}")
                return db_snapshot.id

        except Exception as e:
            logger.error(f"Failed to save snapshot - Error: {str(e)}")
            raise

    def get_recent_snapshots(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get recent snapshots from the database.

        Args:
            hours: Number of hours to look back

        Returns:
            List of snapshot dictionaries
        """
        try:
            cutoff_time = datetime.now() - timedelta(hours=hours)

            with self.SessionLocal() as session:
                snapshots = (
                    session.query(SystemSnapshotModel)
                    .filter(SystemSnapshotModel.timestamp >= cutoff_time)
                    .order_by(SystemSnapshotModel.timestamp.desc())
                    .all()
                )

                result = []
                for snapshot in snapshots:
                    # Parse JSON fields
                    try:
                        disk_partitions = json.loads(snapshot.disk_partitions or "{}")
                        network_interfaces = json.loads(snapshot.network_interfaces or "{}")
                        top_cpu_processes = json.loads(snapshot.top_cpu_processes or "[]")
                        top_memory_processes = json.loads(snapshot.top_memory_processes or "[]")
                    except json.JSONDecodeError:
                        disk_partitions = {}
                        network_interfaces = {}
                        top_cpu_processes = []
                        top_memory_processes = []

                    result.append({
                        "id": snapshot.id,
                        "timestamp": snapshot.timestamp.isoformat(),
                        "cpu": {
                            "usage_percent": snapshot.cpu_usage_percent,
                            "core_count": snapshot.cpu_core_count,
                            "frequency_mhz": snapshot.cpu_frequency_mhz,
                        },
                        "memory": {
                            "percent_used": snapshot.memory_percent_used,
                            "total_bytes": snapshot.memory_total_bytes,
                            "available_bytes": snapshot.memory_available_bytes,
                            "used_bytes": snapshot.memory_used_bytes,
                        },
                        "disk": {
                            "partitions": disk_partitions,
                        },
                        "network": {
                            "interfaces": network_interfaces,
                        },
                        "process": {
                            "total_processes": snapshot.total_processes,
                            "top_cpu_processes": top_cpu_processes,
                            "top_memory_processes": top_memory_processes,
                        },
                    })

                logger.debug(f"Retrieved recent snapshots - Count: {len(result)}, Hours: {hours}")
                return result

        except Exception as e:
            logger.error(f"Failed to get recent snapshots - Error: {str(e)}")
            return []

    def get_aggregated_metrics(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get aggregated metrics for the specified time period.

        Args:
            hours: Number of hours to aggregate

        Returns:
            Dictionary with aggregated metrics
        """
        try:
            snapshots = self.get_recent_snapshots(hours)

            if not snapshots:
                return {}

            # Extract metrics for aggregation
            cpu_usage_values = [s["cpu"]["usage_percent"] for s in snapshots]
            memory_usage_values = [s["memory"]["percent_used"] for s in snapshots]

            # Calculate statistics
            cpu_avg = sum(cpu_usage_values) / len(cpu_usage_values) if cpu_usage_values else 0
            cpu_max = max(cpu_usage_values) if cpu_usage_values else 0
            cpu_min = min(cpu_usage_values) if cpu_usage_values else 0

            memory_avg = sum(memory_usage_values) / len(memory_usage_values) if memory_usage_values else 0
            memory_max = max(memory_usage_values) if memory_usage_values else 0
            memory_min = min(memory_usage_values) if memory_usage_values else 0

            return {
                "time_range_hours": hours,
                "snapshot_count": len(snapshots),
                "cpu": {
                    "average_percent": cpu_avg,
                    "max_percent": cpu_max,
                    "min_percent": cpu_min,
                    "samples": len(cpu_usage_values),
                },
                "memory": {
                    "average_percent": memory_avg,
                    "max_percent": memory_max,
                    "min_percent": memory_min,
                    "samples": len(memory_usage_values),
                },
                "period_start": min(s["timestamp"] for s in snapshots) if snapshots else None,
                "period_end": max(s["timestamp"] for s in snapshots) if snapshots else None,
            }

        except Exception as e:
            logger.error(f"Failed to get aggregated metrics - Error: {str(e)}")
            return {}

    def close(self) -> None:
        """Close database connections."""
        try:
            self.engine.dispose()
            logger.debug("Database connections closed")
        except Exception as e:
            logger.error(f"Failed to close database connections - Error: {str(e)}")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
