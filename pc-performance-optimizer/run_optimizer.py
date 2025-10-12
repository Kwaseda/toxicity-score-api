#!/usr/bin/env python3
"""
PC Performance Optimizer - Easy Entry Point

This script provides a simple way to run the PC Performance Optimizer
without needing to understand the internal structure.

Usage:
    python run_optimizer.py optimize    # Run optimizations
    python run_optimizer.py status      # Check system status
    python run_optimizer.py help        # Show all options
"""

import sys
import os
import time
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from src.utils.logging import logger, PerformanceTimer
from src.utils.config import get_settings
from src.data_pipeline.collectors import SystemMetricsCollector
from src.optimizer_core import get_optimization_orchestrator
from src.interfaces.cli import cli


def run_optimization(dry_run: bool = False, categories: list = None):
    """Run the optimization process."""
    logger.info("Starting PC Performance Optimizer")

    with PerformanceTimer("complete_optimization"):
        # Get current system state
        collector = SystemMetricsCollector()
        system_state = collector.collect_snapshot().to_dict()

        logger.info(f"System metrics collected - CPU: {system_state['cpu']['usage_percent']:.1f}%, Memory: {system_state['memory']['percent_used']:.1f}%")

        # Get optimization orchestrator
        orchestrator = get_optimization_orchestrator()

        # Run optimization
        session = orchestrator.run_optimization(
            system_state,
            categories=categories,
            dry_run=dry_run,
            safety_checks=True
        )

        # Display results
        logger.info(f"Optimization completed - Session: {session.session_id}, Success: {session.success_rate:.1f}%, Safety: {session.safety_score:.2f}, Rules: {len(session.results)}")

        return session


def show_status(detailed: bool = False):
    """Show current system status."""
    logger.info("Checking system status")

    # Get current system state
    collector = SystemMetricsCollector()
    system_state = collector.collect_snapshot()

    # Display basic status
    print("System Status")
    print("=" * 50)
    print(f"CPU Usage: {system_state.cpu.usage_percent:.1f}%")
    print(f"Memory Usage: {system_state.memory.percent_used:.1f}%")
    print(f"Total Processes: {system_state.process.total_processes}")
    print(f"CPU Cores: {system_state.cpu.core_count}")
    print(f"Memory Total: {system_state.memory.total_bytes / 1024**3:.1f}GB")

    if detailed:
        print("\n🔍 Detailed Information")
        print("-" * 30)

        # Show top CPU processes
        print("\nTop CPU Processes:")
        for proc in system_state.process.top_cpu_processes[:3]:
            print(f"  {proc['name']}: {proc['cpu_percent']:.1f}%")

        # Show top memory processes
        print("\nTop Memory Processes:")
        for proc in system_state.process.top_memory_processes[:3]:
            print(f"  {proc['name']}: {proc['memory_percent']:.1f}%")


def show_recommendations():
    """Show optimization recommendations."""
    logger.info("Generating optimization recommendations")

    # Get current system state
    collector = SystemMetricsCollector()
    system_state = collector.collect_snapshot().to_dict()

    # Get orchestrator
    orchestrator = get_optimization_orchestrator()

    # Get recommendations
    recommendations = orchestrator.get_recommended_optimizations(
        system_state,
        max_recommendations=5
    )

    if recommendations:
        print("💡 Optimization Recommendations")
        print("=" * 50)

        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec['rule_name']}")
            print(f"   Category: {rec['category']}")
            # Safely format impact as float, fallback to string if needed
            try:
                impact_val = float(rec['estimated_impact'])
                print(f"   Impact: {impact_val:.1f}")
            except (ValueError, TypeError):
                print(f"   Impact: {rec['estimated_impact']}")
            
            # Safely format safety score as float and show level
            try:
                safety_val = float(rec['safety_score'])
                safety_level = rec.get('level', 'unknown')
                print(f"   Safety: {safety_val:.2f} ({safety_level})")
            except (ValueError, TypeError):
                print(f"   Safety: {rec['safety_score']}")
            
            print(f"   Description: {rec['description']}")
            print()
    else:
        print("✅ No specific optimizations recommended at this time.")
        print("   Your system is running optimally!")


def monitor_system(duration: int = 60):
    """Monitor system for specified duration."""
    logger.info(f"Starting system monitoring for {duration} seconds")

    print(f"📈 Monitoring system for {duration} seconds...")
    print("=" * 50)

    start_time = time.time()
    end_time = start_time + duration

    while time.time() < end_time:
        # Get current metrics
        collector = SystemMetricsCollector()
        snapshot = collector.collect_snapshot()

        # Display current status
        elapsed = int(time.time() - start_time)
        print(f"\r[{elapsed:2d}s] CPU: {snapshot.cpu.usage_percent:5.1f}% Memory: {snapshot.memory.percent_used:5.1f}%", end="")

        time.sleep(2)  # Update every 2 seconds

    print("\n\n✅ Monitoring complete!")


def show_rules():
    """Show available optimization rules."""
    logger.info("Listing available optimization rules")

    # Get orchestrator
    orchestrator = get_optimization_orchestrator()

    # Get available rules
    available = orchestrator.get_available_optimizations()

    print("🔧 Available Optimization Rules")
    print("=" * 50)
    print(f"Total Rules: {available['total_rules']}")
    print(f"Categories: {', '.join(available['rules_by_category'].keys())}")

    print("\n📋 Rules by Category:")
    # Group rules by category for display
    rules_by_cat = {}
    for rule_meta in available['rules']:
        cat = rule_meta['category']
        if cat not in rules_by_cat:
            rules_by_cat[cat] = []
        rules_by_cat[cat].append(rule_meta)
    
    for category, rules in rules_by_cat.items():
        print(f"\n{category}:")
        for rule in rules:
            print(f"  • {rule['name']}: {rule['description']}")


def main():
    """Main entry point."""

    # Parse command line arguments
    if len(sys.argv) < 2:
        print("PC Performance Optimizer")
        print("Usage:")
        print("  python run_optimizer.py optimize [--dry-run]")
        print("  python run_optimizer.py status [--detailed]")
        print("  python run_optimizer.py recommend")
        print("  python run_optimizer.py monitor [--duration N]")
        print("  python run_optimizer.py rules")
        print("  python run_optimizer.py help")
        return

    command = sys.argv[1]

    try:
        if command == "optimize":
            dry_run = "--dry-run" in sys.argv
            run_optimization(dry_run=dry_run)

        elif command == "status":
            detailed = "--detailed" in sys.argv
            show_status(detailed=detailed)

        elif command == "recommend":
            show_recommendations()

        elif command == "monitor":
            duration = 60  # Default 60 seconds
            for i, arg in enumerate(sys.argv):
                if arg == "--duration" and i + 1 < len(sys.argv):
                    try:
                        duration = int(sys.argv[i + 1])
                        break
                    except ValueError:
                        pass
            monitor_system(duration)

        elif command == "rules":
            show_rules()

        elif command == "help":
            print("PC Performance Optimizer - Help")
            print("=" * 40)
            print()
            print("Commands:")
            print("  optimize [--dry-run]    Run optimizations (safe mode with --dry-run)")
            print("  status [--detailed]     Show current system status")
            print("  recommend               Show optimization recommendations")
            print("  monitor [--duration N]  Monitor system for N seconds")
            print("  rules                   List available optimization rules")
            print()
            print("Examples:")
            print("  python run_optimizer.py optimize --dry-run")
            print("  python run_optimizer.py status --detailed")
            print("  python run_optimizer.py recommend")
            print("  python run_optimizer.py monitor --duration 120")

        else:
            print(f"Unknown command: {command}")
            print("Use 'python run_optimizer.py help' for available commands")

    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"❌ Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
