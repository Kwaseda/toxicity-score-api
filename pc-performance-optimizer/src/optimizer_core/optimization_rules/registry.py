"""
Optimization Rule Registry

This module provides a registry for managing optimization rules and their execution.

Educational Notes:
- Registry pattern enables dynamic rule loading and management
- Plugin architecture allows extensible optimization strategies
- Rule prioritization ensures critical optimizations run first
- Metadata tracking enables rule effectiveness analysis
"""

import inspect
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Callable, Type
from datetime import datetime

from src.utils.logging import logger


class OptimizationLevel(Enum):
    """Optimization severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class OptimizationCategory(Enum):
    """Categories of optimizations."""
    CPU = "cpu"
    MEMORY = "memory"
    STORAGE = "storage"
    NETWORK = "network"
    SYSTEM = "system"
    APPLICATION = "application"


@dataclass
class OptimizationResult:
    """
    Result of an optimization rule execution.

    Educational Notes:
    - Structured results enable analysis and rollback
    - Success/failure tracking for reliability metrics
    - Timing information for performance analysis
    """
    rule_name: str
    success: bool
    timestamp: datetime
    execution_time_ms: float
    changes_made: List[str] = field(default_factory=list)
    metrics_before: Dict[str, Any] = field(default_factory=dict)
    metrics_after: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None
    rollback_possible: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'rule_name': self.rule_name,
            'success': self.success,
            'timestamp': self.timestamp.isoformat(),
            'execution_time_ms': self.execution_time_ms,
            'changes_made': self.changes_made,
            'metrics_before': self.metrics_before,
            'metrics_after': self.metrics_after,
            'error_message': self.error_message,
            'rollback_possible': self.rollback_possible,
        }


@dataclass
class RuleMetadata:
    """
    Metadata for optimization rules.

    Educational Notes:
    - Metadata enables intelligent rule selection
    - Versioning supports rule evolution
    - Dependencies ensure execution order
    """
    name: str
    description: str
    category: OptimizationCategory
    level: OptimizationLevel
    priority: int  # Higher numbers run first
    version: str
    author: str
    dependencies: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    enabled: bool = True
    safe_to_run: bool = True  # If False, requires manual confirmation

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'name': self.name,
            'description': self.description,
            'category': self.category.value,
            'level': self.level.value,
            'priority': self.priority,
            'version': self.version,
            'author': self.author,
            'dependencies': self.dependencies,
            'tags': self.tags,
            'enabled': self.enabled,
            'safe_to_run': self.safe_to_run,
        }


class OptimizationRule(ABC):
    """
    Abstract base class for optimization rules.

    Educational Notes:
    - Abstract base classes define contracts for implementations
    - Template method pattern for consistent execution flow
    - Metadata provides self-describing capabilities
    """

    def __init__(self):
        """Initialize the optimization rule."""
        self.metadata = self._get_metadata()
        logger.info(f"Optimization rule initialized - Name: {self.metadata.name}, Category: {self.metadata.category.value}")

    @abstractmethod
    def _get_metadata(self) -> RuleMetadata:
        """Return rule metadata."""
        pass

    @abstractmethod
    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """
        Check if this rule can be applied to the current system state.

        Args:
            system_state: Current system metrics and state

        Returns:
            True if the rule should be applied
        """
        pass

    @abstractmethod
    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """
        Apply the optimization rule.

        Args:
            system_state: Current system metrics and state

        Returns:
            Result of the optimization attempt
        """
        pass

    def get_estimated_impact(self, system_state: Dict[str, Any]) -> float:
        """
        Estimate the impact of applying this rule.

        Args:
            system_state: Current system metrics and state

        Returns:
            Estimated improvement as a percentage (0.0 to 1.0)
        """
        # Default implementation - rules should override for better estimates
        return 0.1

    def validate_prerequisites(self, system_state: Dict[str, Any]) -> List[str]:
        """
        Validate that prerequisites for this rule are met.

        Args:
            system_state: Current system metrics and state

        Returns:
            List of prerequisite validation errors
        """
        return []


class RuleRegistry:
    """
    Registry for managing optimization rules.

    Educational Notes:
    - Singleton pattern ensures consistent rule management
    - Dynamic loading enables plugin-based extensibility
    - Priority ordering ensures critical rules run first
    - Metadata tracking enables rule analytics

    Usage:
        registry = RuleRegistry()
        registry.register_rule(MyOptimizationRule)
        applicable_rules = registry.get_applicable_rules(system_state)
    """

    _instance: Optional['RuleRegistry'] = None

    def __new__(cls) -> 'RuleRegistry':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, '_rules'):
            self._rules: Dict[str, Type[OptimizationRule]] = {}
            self._rule_instances: Dict[str, OptimizationRule] = {}
            self._execution_history: List[OptimizationResult] = []
            self._load_builtin_rules()

    def register_rule(self, rule_class: Type[OptimizationRule]) -> None:
        """
        Register an optimization rule class.

        Args:
            rule_class: Class inheriting from OptimizationRule
        """
        metadata = rule_class()._get_metadata()
        rule_name = metadata.name

        if rule_name in self._rules:
            logger.warning(f"Rule already registered, overwriting - Name: {rule_name}")

        self._rules[rule_name] = rule_class
        logger.info(f"Rule registered - Name: {rule_name}, Category: {metadata.category.value}")

    def unregister_rule(self, rule_name: str) -> None:
        """Unregister a rule by name."""
        if rule_name in self._rules:
            del self._rules[rule_name]
            if rule_name in self._rule_instances:
                del self._rule_instances[rule_name]
            logger.info(f"Rule unregistered - Name: {rule_name}")
        else:
            logger.warning(f"Rule not found for unregistration - Name: {rule_name}")

    def get_rule(self, rule_name: str) -> Optional[OptimizationRule]:
        """Get a rule instance by name."""
        if rule_name not in self._rule_instances:
            if rule_name in self._rules:
                self._rule_instances[rule_name] = self._rules[rule_name]()
            else:
                return None

        return self._rule_instances[rule_name]

    def get_applicable_rules(
        self,
        system_state: Dict[str, Any],
        category: Optional[OptimizationCategory] = None,
        max_rules: Optional[int] = None,
    ) -> List[OptimizationRule]:
        """
        Get rules that can be applied to the current system state.

        Args:
            system_state: Current system metrics and state
            category: Optional category filter
            max_rules: Maximum number of rules to return

        Returns:
            List of applicable rules, sorted by priority
        """
        applicable = []

        for rule_name, rule_class in self._rules.items():
            try:
                rule = self.get_rule(rule_name)
                if not rule:
                    continue

                # Check if rule is enabled
                if not rule.metadata.enabled:
                    continue

                # Check category filter
                if category and rule.metadata.category != category:
                    continue

                # Check if rule can be applied
                if rule.can_apply(system_state):
                    # Validate prerequisites
                    errors = rule.validate_prerequisites(system_state)
                    if errors:
                        logger.debug(f"Rule prerequisites not met - Name: {rule_name}, Errors: {errors}")
                        continue

                    applicable.append(rule)

            except Exception as e:
                logger.error(f"Error checking rule applicability - Name: {rule_name}, Error: {str(e)}")

        # Sort by priority (higher priority first)
        applicable.sort(key=lambda r: r.metadata.priority, reverse=True)

        # Limit results if requested
        if max_rules:
            applicable = applicable[:max_rules]

        logger.info(f"Applicable rules found - Count: {len(applicable)}, Category: {category.value if category else 'all'}")

        return applicable

    def execute_rules(
        self,
        system_state: Dict[str, Any],
        rules: Optional[List[str]] = None,
        category: Optional[OptimizationCategory] = None,
        dry_run: bool = False,
    ) -> List[OptimizationResult]:
        """
        Execute optimization rules.

        Args:
            system_state: Current system metrics and state
            rules: Specific rule names to execute (None for all applicable)
            category: Category filter
            dry_run: If True, simulate execution without changes

        Returns:
            List of execution results
        """
        results = []

        if rules:
            # Execute specific rules
            rule_instances = [self.get_rule(name) for name in rules if self.get_rule(name)]
        else:
            # Get applicable rules
            rule_instances = self.get_applicable_rules(system_state, category)

        for rule in rule_instances:
            try:
                logger.info(f"Executing optimization rule - Name: {rule.metadata.name}, Dry-run: {dry_run}")

                if dry_run:
                    # Simulate execution
                    result = OptimizationResult(
                        rule_name=rule.metadata.name,
                        success=True,
                        timestamp=datetime.now(),
                        execution_time_ms=0.1,
                        changes_made=["simulated_optimization"],
                    )
                else:
                    # Execute actual optimization
                    result = rule.apply(system_state)

                results.append(result)
                self._execution_history.append(result)

                if result.success:
                    logger.info(f"Rule executed successfully - Name: {result.rule_name}, Changes: {result.changes_made}")
                else:
                    logger.warning(f"Rule execution failed - Name: {result.rule_name}, Error: {result.error_message}")

            except Exception as e:
                logger.error(f"Exception during rule execution - Name: {rule.metadata.name}, Error: {str(e)}")

                result = OptimizationResult(
                    rule_name=rule.metadata.name,
                    success=False,
                    timestamp=datetime.now(),
                    execution_time_ms=0.0,
                    error_message=str(e),
                )
                results.append(result)
                self._execution_history.append(result)

        logger.info(f"Rule execution completed - Total: {len(results)}, Successful: {sum(1 for r in results if r.success)}")

        return results

    def get_execution_history(
        self,
        limit: Optional[int] = None,
        successful_only: bool = False,
    ) -> List[OptimizationResult]:
        """Get execution history."""
        history = self._execution_history

        if successful_only:
            history = [r for r in history if r.success]

        if limit:
            history = history[-limit:]

        return history

    def get_rule_statistics(self) -> Dict[str, Any]:
        """Get statistics about registered rules."""
        rules_by_category = {}
        rules_by_level = {}

        for rule in self._rules.values():
            metadata = rule()._get_metadata()

            # Count by category
            category = metadata.category.value
            rules_by_category[category] = rules_by_category.get(category, 0) + 1

            # Count by level
            level = metadata.level.value
            rules_by_level[level] = rules_by_level.get(level, 0) + 1

        # Execution statistics
        total_executions = len(self._execution_history)
        successful_executions = sum(1 for r in self._execution_history if r.success)
        success_rate = (successful_executions / total_executions * 100) if total_executions > 0 else 0

        return {
            'total_rules': len(self._rules),
            'rules_by_category': rules_by_category,
            'rules_by_level': rules_by_level,
            'total_executions': total_executions,
            'successful_executions': successful_executions,
            'success_rate': success_rate,
        }

    def enable_rule(self, rule_name: str) -> bool:
        """Enable a rule."""
        rule = self.get_rule(rule_name)
        if rule:
            rule.metadata.enabled = True
            logger.info(f"Rule enabled - Name: {rule_name}")
            return True
        return False

    def disable_rule(self, rule_name: str) -> bool:
        """Disable a rule."""
        rule = self.get_rule(rule_name)
        if rule:
            rule.metadata.enabled = False
            logger.info(f"Rule disabled - Name: {rule_name}")
            return True
        return False

    def _load_builtin_rules(self) -> None:
        """Load built-in optimization rules."""
        # This will be populated as we implement specific rules
        # Note: Rules are auto-registered via @register_rule decorator
        pass

    def get_available_rules(self) -> List[RuleMetadata]:
        """Get metadata for all registered rules."""
        return [rule_class()._get_metadata() for rule_class in self._rules.values()]


# Global registry instance
rule_registry = RuleRegistry()


def register_rule(rule_class: Type[OptimizationRule]) -> Type[OptimizationRule]:
    """
    Decorator to register optimization rules.

    Educational Notes:
    - Decorators provide clean syntax for rule registration
    - Automatic registration simplifies rule development
    - Enables plugin-like architecture for extensibility
    """
    rule_registry.register_rule(rule_class)
    return rule_class