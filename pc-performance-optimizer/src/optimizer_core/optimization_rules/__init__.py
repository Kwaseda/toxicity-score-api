"""
Optimization Rules Package

Contains domain-specific optimization rules for CPU, memory, storage, etc.

Educational Notes:
- Rule-based systems allow flexible and extensible optimization strategies
- Each rule can be independently tested and modified
"""

from .registry import RuleRegistry, rule_registry

# Import all rule modules to trigger @register_rule decorators
from . import cpu
from . import memory
from . import storage

__all__ = ["RuleRegistry", "rule_registry"]