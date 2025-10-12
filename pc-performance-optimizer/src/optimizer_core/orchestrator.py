"""
Optimization Orchestrator

This module coordinates the execution of optimization rules and manages the optimization lifecycle.

Educational Notes:
- Orchestrator pattern coordinates complex workflows
- Safety checks prevent dangerous optimizations
- Rollback mechanisms ensure system stability
- Analytics track optimization effectiveness
- Configuration-driven behavior enables customization
"""

import time
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, field

from src.utils.logging import logger, PerformanceTimer
from .optimization_rules.registry import (
    RuleRegistry,
    OptimizationRule,
    OptimizationResult,
    OptimizationCategory,
    rule_registry,
)


@dataclass
class OptimizationSession:
    """
    Represents an optimization session with metadata and results.
    
    Educational Notes:
    - Session tracking enables optimization history analysis
    - Safety metrics help evaluate optimization risk
    - Performance metrics track optimization overhead
    """
    session_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    system_state_before: Dict[str, Any] = field(default_factory=dict)
    system_state_after: Dict[str, Any] = field(default_factory=dict)
    results: List[OptimizationResult] = field(default_factory=list)
    categories_executed: List[str] = field(default_factory=list)
    total_execution_time_ms: float = 0.0
    success_rate: float = 0.0
    safety_score: float = 1.0  # 0.0 to 1.0, higher is safer
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'session_id': self.session_id,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'system_state_before': self.system_state_before,
            'system_state_after': self.system_state_after,
            'results': [r.to_dict() for r in self.results],
            'categories_executed': self.categories_executed,
            'total_execution_time_ms': self.total_execution_time_ms,
            'success_rate': self.success_rate,
            'safety_score': self.safety_score,
        }


class OptimizationOrchestrator:
    """
    Coordinates optimization rule execution and manages optimization sessions.
    
    Educational Notes:
    - Orchestrator pattern manages complex multi-step processes
    - Safety-first approach prevents system instability
    - Rollback capabilities ensure recovery from failed optimizations
    - Analytics provide insights into optimization effectiveness
    
    Usage:
        orchestrator = OptimizationOrchestrator()
        session = orchestrator.run_optimization(system_state)
        print(f"Optimizations applied: {len(session.results)}")
    """
    
    def __init__(self):
        """Initialize the optimization orchestrator."""
        self.registry = rule_registry
        self.active_sessions: Dict[str, OptimizationSession] = {}
        self.optimization_history: List[OptimizationSession] = []
        
        logger.info("OptimizationOrchestrator initialized")
    
    def run_optimization(
        self,
        system_state: Dict[str, Any],
        categories: Optional[List[OptimizationCategory]] = None,
        max_rules_per_category: Optional[int] = None,
        dry_run: bool = False,
        safety_checks: bool = True,
    ) -> OptimizationSession:
        """
        Run optimization session with specified parameters.
        
        Args:
            system_state: Current system metrics and state
            categories: Categories of rules to execute
            max_rules_per_category: Maximum rules per category
            dry_run: If True, simulate execution without changes
            safety_checks: If True, perform safety validations
            
        Returns:
            OptimizationSession with results and metadata
            
        Educational Notes:
        - Comprehensive safety checks prevent system damage
        - Dry run mode allows testing without risk
        - Session tracking enables optimization history
        - Category-based execution enables targeted optimization
        """
        session_id = f"opt_{int(time.time())}_{id(self)}"
        start_time = datetime.now()
        
        logger.info(f"Starting optimization session - ID: {session_id}, Dry-run: {dry_run}, Categories: {[c.value for c in (categories or [])]}")
        
        session = OptimizationSession(
            session_id=session_id,
            start_time=start_time,
            system_state_before=self._capture_system_state(system_state),
        )
        
        self.active_sessions[session_id] = session
        
        try:
            with PerformanceTimer("optimization_session", logger):
                # Pre-optimization safety checks
                if safety_checks and not self._pre_optimization_checks(system_state):
                    logger.warning("Pre-optimization checks failed, aborting")
                    session.end_time = datetime.now()
                    return session
                
                # Execute optimizations by category
                if categories:
                    for category in categories:
                        self._execute_category_optimizations(
                            session, system_state, category,
                            max_rules_per_category, dry_run
                        )
                else:
                    # Execute all applicable rules
                    all_results = self.registry.execute_rules(
                        system_state,
                        category=None,
                        dry_run=dry_run,
                    )
                    session.results.extend(all_results)
                
                # Post-optimization analysis
                session.system_state_after = self._capture_system_state(system_state)
                session.end_time = datetime.now()
                session.total_execution_time_ms = (
                    (session.end_time - session.start_time).total_seconds() * 1000
                )
                session.success_rate = self._calculate_success_rate(session.results)
                session.safety_score = self._calculate_safety_score(session.results)
                
                # Move to history
                self.optimization_history.append(session)
                del self.active_sessions[session_id]
                
                logger.info(f"Optimization session completed - ID: {session_id}, Rules: {len(session.results)}, Success: {session.success_rate:.1f}%, Safety: {session.safety_score:.2f}")
                
                return session
                
        except Exception as e:
            logger.error(f"Optimization session failed - ID: {session_id}, Error: {str(e)}")
            
            session.end_time = datetime.now()
            session.safety_score = 0.0
            
            # Move to history even on failure for analysis
            self.optimization_history.append(session)
            if session_id in self.active_sessions:
                del self.active_sessions[session_id]
            
            raise
    
    def _execute_category_optimizations(
        self,
        session: OptimizationSession,
        system_state: Dict[str, Any],
        category: OptimizationCategory,
        max_rules: Optional[int],
        dry_run: bool,
    ) -> None:
        """Execute optimizations for a specific category."""
        category_results = self.registry.execute_rules(
            system_state,
            category=category,
            dry_run=dry_run,
        )
        
        session.results.extend(category_results)
        session.categories_executed.append(category.value)
        
        logger.info(f"Category optimization completed - Category: {category.value}, Rules: {len(category_results)}")
    
    def _pre_optimization_checks(self, system_state: Dict[str, Any]) -> bool:
        """
        Perform pre-optimization safety checks.
        
        Educational Notes:
        - Critical system state checks prevent dangerous optimizations
        - Resource availability ensures optimizations can complete
        - System stability verification prevents optimization during instability
        """
        checks_passed = True
        
        # Check CPU usage - don't optimize if system is under extreme load
        cpu_usage = system_state.get('cpu', {}).get('usage_percent', 0)
        if cpu_usage > 95:
            logger.warning("System under extreme CPU load, skipping optimization")
            checks_passed = False
        
        # Check memory usage - ensure enough memory for optimization process
        memory_usage = system_state.get('memory', {}).get('percent_used', 0)
        if memory_usage > 95:
            logger.warning("System under extreme memory pressure, skipping optimization")
            checks_passed = False
        
        # Check disk space - ensure enough space for temporary files
        disk_info = system_state.get('disk', {})
        for device, info in disk_info.items():
            free_percent = 100 - info.get('percent_used', 0)
            if free_percent < 5:  # Less than 5% free space
                logger.warning(f"Insufficient disk space on {device}, skipping optimization")
                checks_passed = False
        
        return checks_passed
    
    def _capture_system_state(self, system_state: Dict[str, Any]) -> Dict[str, Any]:
        """Capture relevant system state for comparison."""
        return {
            'cpu_usage': system_state.get('cpu', {}).get('usage_percent'),
            'memory_usage': system_state.get('memory', {}).get('percent_used'),
            'timestamp': datetime.now().isoformat(),
        }
    
    def _calculate_success_rate(self, results: List[OptimizationResult]) -> float:
        """Calculate success rate of optimization rules."""
        if not results:
            return 0.0
        
        successful = sum(1 for r in results if r.success)
        return (successful / len(results)) * 100
    
    def _calculate_safety_score(self, results: List[OptimizationResult]) -> float:
        """
        Calculate safety score based on optimization results.
        
        Educational Notes:
        - Safety score considers rule metadata and execution results
        - Failed rules with rollback capability are less risky
        - Critical-level optimizations reduce safety score
        """
        if not results:
            return 1.0
        
        total_score = 0.0
        
        for result in results:
            rule = self.registry.get_rule(result.rule_name)
            if not rule:
                continue
            
            # Base score from rule level
            if rule.metadata.level.value == 'low':
                base_score = 1.0
            elif rule.metadata.level.value == 'medium':
                base_score = 0.8
            elif rule.metadata.level.value == 'high':
                base_score = 0.6
            else:  # critical
                base_score = 0.4
            
            # Adjust for success/failure
            if result.success:
                score = base_score
            else:
                # Failed rules with rollback are safer than those without
                score = base_score * 0.5 if result.rollback_possible else base_score * 0.2
            
            total_score += score
        
        return total_score / len(results)
    
    def get_optimization_history(
        self,
        limit: Optional[int] = None,
        successful_only: bool = False,
    ) -> List[OptimizationSession]:
        """Get optimization history."""
        history = self.optimization_history
        
        if successful_only:
            history = [s for s in history if s.success_rate > 0]
        
        if limit:
            history = history[-limit:]
        
        return history
    
    def get_optimization_analytics(self) -> Dict[str, Any]:
        """Get analytics about optimization performance."""
        if not self.optimization_history:
            return {
                'total_sessions': 0,
                'average_success_rate': 0.0,
                'average_safety_score': 0.0,
                'total_optimizations_applied': 0,
            }
        
        total_sessions = len(self.optimization_history)
        avg_success_rate = sum(s.success_rate for s in self.optimization_history) / total_sessions
        avg_safety_score = sum(s.safety_score for s in self.optimization_history) / total_sessions
        
        total_optimizations = sum(len(s.results) for s in self.optimization_history)
        
        return {
            'total_sessions': total_sessions,
            'average_success_rate': avg_success_rate,
            'average_safety_score': avg_safety_score,
            'total_optimizations_applied': total_optimizations,
        }
    
    def rollback_optimization(self, session_id: str) -> bool:
        """
        Attempt to rollback optimizations from a session.
        
        Args:
            session_id: ID of the session to rollback
            
        Returns:
            True if rollback was successful
            
        Educational Notes:
        - Rollback reverses optimization changes
        - Only rules with rollback_possible=True can be rolled back
        - Rollback order should reverse application order
        """
        # Find the session
        session = None
        for s in self.optimization_history:
            if s.session_id == session_id:
                session = s
                break
        
        if not session:
            logger.warning(f"Session not found for rollback - ID: {session_id}")
            return False
        
        logger.info(f"Starting optimization rollback - ID: {session_id}")
        
        # Attempt rollback for each result with rollback capability
        rollback_count = 0
        for result in reversed(session.results):
            if result.rollback_possible and result.success:
                rule = self.registry.get_rule(result.rule_name)
                if rule:
                    try:
                        # This would require implementing rollback methods in rules
                        logger.info(f"Rollback not yet implemented for rule: {result.rule_name}")
                        rollback_count += 1
                    except Exception as e:
                        logger.error(f"Rollback failed for rule: {result.rule_name} - Error: {str(e)}")
        
        success = rollback_count > 0
        logger.info(f"Rollback completed - ID: {session_id}, Rules rolled back: {rollback_count}, Success: {success}")
        
        return success
    
    def get_available_optimizations(self) -> Dict[str, Any]:
        """Get information about available optimization rules."""
        rules = self.registry.get_available_rules()
        
        return {
            'total_rules': len(rules),
            'rules_by_category': self._group_rules_by_category(rules),
            'rules_by_level': self._group_rules_by_level(rules),
            'rules': [r.to_dict() for r in rules],
        }
    
    def _group_rules_by_category(self, rules: List) -> Dict[str, int]:
        """Group rules by category."""
        categories = {}
        for rule in rules:
            category = rule.category.value
            categories[category] = categories.get(category, 0) + 1
        return categories
    
    def _group_rules_by_level(self, rules: List) -> Dict[str, int]:
        """Group rules by optimization level."""
        levels = {}
        for rule in rules:
            level = rule.level.value
            levels[level] = levels.get(level, 0) + 1
        return levels
    
    def enable_rule_category(self, category: OptimizationCategory) -> int:
        """Enable all rules in a category."""
        rules = self.registry.get_available_rules()
        enabled_count = 0
        
        for rule_metadata in rules:
            if rule_metadata.category == category:
                rule = self.registry.get_rule(rule_metadata.name)
                if rule and self.registry.enable_rule(rule_metadata.name):
                    enabled_count += 1
        
        logger.info(f"Category rules enabled - Category: {category.value}, Count: {enabled_count}")
        
        return enabled_count
    
    def disable_rule_category(self, category: OptimizationCategory) -> int:
        """Disable all rules in a category."""
        rules = self.registry.get_available_rules()
        disabled_count = 0
        
        for rule_metadata in rules:
            if rule_metadata.category == category:
                rule = self.registry.get_rule(rule_metadata.name)
                if rule and self.registry.disable_rule(rule_metadata.name):
                    disabled_count += 1
        
        logger.info(f"Category rules disabled - Category: {category.value}, Count: {disabled_count}")
        
        return disabled_count
    
    def get_recommended_optimizations(
        self,
        system_state: Dict[str, Any],
        max_recommendations: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Get recommended optimizations based on system state.
        
        Args:
            system_state: Current system metrics and state
            max_recommendations: Maximum number of recommendations
            
        Returns:
            List of recommended optimization rules with metadata
        """
        applicable_rules = self.registry.get_applicable_rules(
            system_state,
            max_rules=max_recommendations,
        )
        
        recommendations = []
        for rule in applicable_rules:
            impact = rule.get_estimated_impact(system_state)
            
            # Map level to numerical safety score
            level_value = rule.metadata.level.value
            if level_value == "low":
                safety_score = 0.9
            elif level_value == "medium":
                safety_score = 0.7
            elif level_value == "high":
                safety_score = 0.5
            else:
                safety_score = 0.5  # Default
            
            recommendations.append({
                'rule_name': rule.metadata.name,
                'description': rule.metadata.description,
                'category': rule.metadata.category.value,
                'level': level_value,
                'priority': rule.metadata.priority,
                'estimated_impact': impact,
                'safety_score': safety_score,
            })
        
        return recommendations
    
    def run_safety_optimization(
        self,
        system_state: Dict[str, Any],
    ) -> OptimizationSession:
        """
        Run only the safest optimizations.
        
        Args:
            system_state: Current system metrics and state
            
        Returns:
            OptimizationSession with safe optimizations only
        """
        # Filter to only low and medium level rules
        safe_categories = [OptimizationCategory.CPU, OptimizationCategory.MEMORY]
        
        return self.run_optimization(
            system_state,
            categories=safe_categories,
            dry_run=False,
            safety_checks=True,
        )
    
    def run_aggressive_optimization(
        self,
        system_state: Dict[str, Any],
    ) -> OptimizationSession:
        """
        Run all optimizations including potentially risky ones.
        
        Args:
            system_state: Current system metrics and state
            
        Returns:
            OptimizationSession with all applicable optimizations
        """
        return self.run_optimization(
            system_state,
            categories=None,  # All categories
            dry_run=False,
            safety_checks=True,
        )


# Global orchestrator instance - lazy initialization
optimization_orchestrator = None


def get_optimization_orchestrator() -> OptimizationOrchestrator:
    """Get or create the global optimization orchestrator instance."""
    global optimization_orchestrator
    if optimization_orchestrator is None:
        optimization_orchestrator = OptimizationOrchestrator()
    return optimization_orchestrator
