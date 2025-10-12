"""
Configuration management for the PC Performance Optimizer.

This module provides centralized configuration management with support for:
- Environment variables
- Configuration files (YAML, JSON, TOML)
- Command-line overrides
- Type-safe configuration with Pydantic
- Profile-based configurations

Educational Notes:
- Configuration management separates code from configuration
- Pydantic provides runtime type checking and validation
- Dynaconf allows loading from multiple sources with precedence
- Profile-based configs enable different behaviors for different use cases
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Union, Any

from dynaconf import Dynaconf, Validator
from pydantic import BaseModel, Field, ConfigDict
from pydantic_settings import BaseSettings


class LoggingConfig(BaseModel):
    """Logging configuration settings."""

    level: str = Field(default="INFO", description="Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)")
    file_enabled: bool = Field(default=True, description="Enable file logging")
    console_enabled: bool = Field(default=True, description="Enable console logging")
    max_file_size_mb: int = Field(default=10, description="Maximum log file size in MB")
    backup_count: int = Field(default=5, description="Number of backup log files to keep")
    format: str = Field(default="json", description="Log format (json, console)")


class DatabaseConfig(BaseModel):
    """Database configuration settings."""

    url: str = Field(default="sqlite:///data/optimizer.db", description="Database connection URL")
    echo: bool = Field(default=False, description="Echo SQL statements")
    pool_size: int = Field(default=5, description="Connection pool size")
    max_overflow: int = Field(default=10, description="Maximum overflow connections")


class DataCollectionConfig(BaseModel):
    """Data collection configuration settings."""

    enabled: bool = Field(default=True, description="Enable data collection")
    interval_seconds: int = Field(default=60, description="Collection interval in seconds")
    retention_days: int = Field(default=30, description="Data retention period in days")
    batch_size: int = Field(default=100, description="Batch size for data processing")


class OptimizationConfig(BaseModel):
    """Optimization configuration settings."""

    enabled: bool = Field(default=True, description="Enable automatic optimization")
    aggressive_mode: bool = Field(default=False, description="Use aggressive optimization strategies")
    safety_checks: bool = Field(default=True, description="Enable safety checks before applying optimizations")
    rollback_enabled: bool = Field(default=True, description="Enable rollback on optimization failures")


class SchedulerConfig(BaseModel):
    """Scheduler configuration settings."""

    enabled: bool = Field(default=True, description="Enable scheduled tasks")
    timezone: str = Field(default="UTC", description="Timezone for scheduled tasks")
    max_workers: int = Field(default=4, description="Maximum number of worker threads")


class APIConfig(BaseModel):
    """API configuration settings."""

    enabled: bool = Field(default=True, description="Enable REST API")
    host: str = Field(default="localhost", description="API host")
    port: int = Field(default=8000, description="API port")
    cors_origins: List[str] = Field(default=["http://localhost:3000"], description="CORS allowed origins")


class Settings(BaseSettings):
    """
    Main application settings.

    Educational Notes:
    - BaseSettings from pydantic-settings automatically loads from environment variables
    - Field descriptions provide documentation for each setting
    - Nested models allow organized configuration structure
    """

    # Application metadata
    app_name: str = Field(default="PC Performance Optimizer", description="Application name")
    version: str = Field(default="0.1.0", description="Application version")
    environment: str = Field(default="development", description="Environment (development, staging, production)")

    # Core configurations
    logging: LoggingConfig = Field(default_factory=LoggingConfig, description="Logging configuration")
    database: DatabaseConfig = Field(default_factory=DatabaseConfig, description="Database configuration")
    data_collection: DataCollectionConfig = Field(default_factory=DataCollectionConfig, description="Data collection configuration")
    optimization: OptimizationConfig = Field(default_factory=OptimizationConfig, description="Optimization configuration")
    scheduler: SchedulerConfig = Field(default_factory=SchedulerConfig, description="Scheduler configuration")
    api: APIConfig = Field(default_factory=APIConfig, description="API configuration")

    # Feature flags
    enable_ml_optimization: bool = Field(default=False, description="Enable machine learning-based optimization")
    enable_telemetry: bool = Field(default=False, description="Enable anonymous usage telemetry")

    # System-specific settings
    windows_service_mode: bool = Field(default=False, description="Run as Windows service")
    priority_class: str = Field(default="normal", description="Process priority class")

    class Config:
        """Pydantic configuration."""
        model_config = ConfigDict(
            env_prefix="PC_OPTIMIZER_",
            case_sensitive=False,
            env_nested_delimiter="__"
        )

    def model_post_init(self, __context) -> None:
        """Post-initialization hook for additional setup."""
        # Ensure data directory exists
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)

        # Set up logging based on configuration
        if self.logging.console_enabled:
            from .logging import setup_console_logging
            setup_console_logging(self.logging.level)


class ConfigManager:
    """
    Configuration manager that combines Dynaconf and Pydantic settings.

    Educational Notes:
    - Dynaconf provides flexible configuration loading from multiple sources
    - Pydantic provides type safety and validation
    - This combination gives us the best of both worlds
    """

    def __init__(self, config_files: Optional[List[Union[str, Path]]] = None):
        self.config_files = config_files or [
            "configs/default.yaml",
            "configs/local.yaml",  # For local overrides
            "configs/secret.yaml",  # For sensitive data
        ]
        self._settings: Optional[Settings] = None
        self._dynaconf: Optional[Dynaconf] = None

    def _load_dynaconf(self) -> Dynaconf:
        """Load configuration using Dynaconf."""
        if self._dynaconf is None:
            # Ensure config directory exists
            config_dir = Path("configs")
            config_dir.mkdir(exist_ok=True)

            self._dynaconf = Dynaconf(
                settings_files=self.config_files,
                environments=True,
                envvar_prefix="PC_OPTIMIZER",
                env_switcher="ENVIRONMENT",
                load_dotenv=True,
                dotenv_path=".env",
                validators=[
                    Validator("logging.level", must_exist=True, is_in=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]),
                    Validator("database.url", must_exist=True),
                    Validator("optimization.enabled", is_type_of=bool),
                ],
            )

        return self._dynaconf

    def get_settings(self) -> Settings:
        """Get validated application settings."""
        if self._settings is None:
            try:
                # Try to load configuration from Dynaconf
                dynaconf = self._load_dynaconf()

                # Convert to dictionary for Pydantic
                config_dict = {
                    "app_name": dynaconf.get("app_name", "PC Performance Optimizer"),
                    "version": dynaconf.get("version", "0.1.0"),
                    "environment": dynaconf.get("environment", "development"),
                    "logging": dynaconf.get("logging", {}),
                    "database": dynaconf.get("database", {}),
                    "data_collection": dynaconf.get("data_collection", {}),
                    "optimization": dynaconf.get("optimization", {}),
                    "scheduler": dynaconf.get("scheduler", {}),
                    "api": dynaconf.get("api", {}),
                    "enable_ml_optimization": dynaconf.get("enable_ml_optimization", False),
                    "enable_telemetry": dynaconf.get("enable_telemetry", False),
                    "windows_service_mode": dynaconf.get("windows_service_mode", False),
                    "priority_class": dynaconf.get("priority_class", "normal"),
                }

                # Create and validate settings
                self._settings = Settings(**config_dict)

            except Exception:
                # If dynaconf fails (e.g., validation errors), fall back to defaults
                self._settings = Settings()

        return self._settings

    def reload_settings(self) -> Settings:
        """Reload configuration from files and environment."""
        self._settings = None
        self._dynaconf = None
        return self.get_settings()

    def get_config_value(self, key: str, default: Any = None) -> Any:
        """Get a specific configuration value."""
        dynaconf = self._load_dynaconf()
        return dynaconf.get(key, default)

    def set_config_value(self, key: str, value: Any) -> None:
        """Set a configuration value (runtime override)."""
        if self._settings is not None:
            # Update the settings object
            setattr(self._settings, key, value)
        else:
            # Update dynaconf
            dynaconf = self._load_dynaconf()
            dynaconf.set(key, value)


# Global configuration manager instance
config_manager = ConfigManager()


def get_settings() -> Settings:
    """Get the current application settings."""
    return config_manager.get_settings()


def create_default_config() -> None:
    """Create default configuration files if they don't exist."""

    config_dir = Path("configs")
    config_dir.mkdir(exist_ok=True)

    default_config = Path("configs/default.yaml")
    if not default_config.exists():
        config_content = """
# Default configuration for PC Performance Optimizer
app_name: "PC Performance Optimizer"
version: "0.1.0"
environment: "development"

logging:
  level: "INFO"
  file_enabled: true
  console_enabled: true
  max_file_size_mb: 10
  backup_count: 5
  format: "json"

database:
  url: "sqlite:///data/optimizer.db"
  echo: false
  pool_size: 5
  max_overflow: 10

data_collection:
  enabled: true
  interval_seconds: 60
  retention_days: 30
  batch_size: 100

optimization:
  enabled: true
  aggressive_mode: false
  safety_checks: true
  rollback_enabled: true

scheduler:
  enabled: true
  timezone: "UTC"
  max_workers: 4

api:
  enabled: true
  host: "localhost"
  port: 8000
  cors_origins:
    - "http://localhost:3000"

enable_ml_optimization: false
enable_telemetry: false
windows_service_mode: false
priority_class: "normal"
"""
        default_config.write_text(config_content)

    # Create profile configurations
    profiles_dir = Path("configs/profiles")
    profiles_dir.mkdir(exist_ok=True)

    # Gaming profile
    gaming_profile = Path("configs/profiles/gaming.yaml")
    if not gaming_profile.exists():
        gaming_config = """
# Gaming-optimized configuration
optimization:
  aggressive_mode: true
  safety_checks: true

data_collection:
  interval_seconds: 30

scheduler:
  max_workers: 8

priority_class: "high"
"""
        gaming_profile.write_text(gaming_config)

    # Developer profile
    dev_profile = Path("configs/profiles/developer.yaml")
    if not dev_profile.exists():
        dev_config = """
# Development-optimized configuration
logging:
  level: "DEBUG"
  console_enabled: true

optimization:
  safety_checks: true
  rollback_enabled: true

enable_telemetry: false
"""
        dev_profile.write_text(dev_config)

    # Battery saver profile
    battery_profile = Path("configs/profiles/battery_saver.yaml")
    if not battery_profile.exists():
        battery_config = """
# Battery-optimized configuration
optimization:
  aggressive_mode: false

data_collection:
  interval_seconds: 300  # Less frequent collection

scheduler:
  max_workers: 2

priority_class: "low"
"""
        battery_profile.write_text(battery_config)


def load_profile(profile_name: str) -> Settings:
    """
    Load settings for a specific profile.

    Educational Notes:
    - Profiles allow different configurations for different use cases
    - This enables context-aware optimization strategies
    """
    profile_file = Path(f"configs/profiles/{profile_name}.yaml")
    if profile_file.exists():
        # Create config files list, checking if they exist
        config_files = []
        default_config = Path("configs/default.yaml")
        if default_config.exists():
            config_files.append(str(default_config))
        config_files.append(str(profile_file))

        config_manager_with_profile = ConfigManager(config_files)
        return config_manager_with_profile.get_settings()
    else:
        raise ValueError(f"Profile '{profile_name}' not found in configs/profiles/")


# Initialize default configuration on import
create_default_config()