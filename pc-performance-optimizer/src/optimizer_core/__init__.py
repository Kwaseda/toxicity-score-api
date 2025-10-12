"""
Optimizer Core Package

Contains the core optimization logic including orchestrator,
diagnostics, and optimization rules.

Educational Notes:
- Modular package structure improves maintainability
- Each submodule focuses on a specific aspect of optimization
"""

from .orchestrator import OptimizationOrchestrator, OptimizationSession, get_optimization_orchestrator
from .optimization_rules.registry import (
    RuleRegistry,
    OptimizationRule,
    OptimizationResult,
    RuleMetadata,
    OptimizationCategory,
    OptimizationLevel,
    rule_registry,
)

__all__ = [
    "OptimizationOrchestrator",
    "OptimizationSession",
    "RuleRegistry",
    "OptimizationRule",
    "OptimizationResult",
    "RuleMetadata",
    "OptimizationCategory",
    "OptimizationLevel",
    "rule_registry",
    "get_optimization_orchestrator",
]
