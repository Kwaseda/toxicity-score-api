"""
Command-Line Interface for PC Performance Optimizer

This module provides an easy-to-use CLI for running optimizations,
viewing system metrics, and managing the optimizer.

Educational Notes:
- Click framework provides elegant CLI with minimal boilerplate
- Rich library enables beautiful console output with colors and tables
- Typer could be an alternative for type-safe CLI commands
"""

import sys
import time
from pathlib import Path
from typing import Optional, List
from datetime import datetime

import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich import box

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logging import logger, PerformanceTimer
from utils.config import Settings
from data_pipeline.collectors import SystemMetricsCollector
from data_pipeline.repositories import SQLiteRepository
from data_pipeline.transformers import FeatureBuilder, AnomalyDetector
from optimizer_core import OptimizationOrchestrator
from optimizer_core.optimization_rules.registry import OptimizationCategory

console = Console()


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """
    🚀 PC Performance Optimizer - Intelligent System Optimization Tool
    
    Automatically optimize your PC's CPU, memory, and storage performance
    with intelligent rules and safety-first approach.
    """
    pass


@cli.command()
@click.option('--dry-run', is_flag=True, help='Simulate optimizations without making changes')
@click.option('--category', type=click.Choice(['cpu', 'memory', 'storage', 'all']), default='all', help='Optimization category')
@click.option('--aggressive', is_flag=True, help='Run aggressive optimizations (use with caution)')
@click.option('--verbose', '-v', is_flag=True, help='Show detailed output')
def optimize(dry_run: bool, category: str, aggressive: bool, verbose: bool):
    """
    Run system optimizations to improve performance.
    
    Examples:
        optimize                    # Run all safe optimizations
        optimize --dry-run          # Preview optimizations without applying
        optimize --category cpu     # Optimize only CPU performance
        optimize --aggressive       # Run all optimizations including risky ones
    """
    console.print(Panel.fit(
        "🚀 [bold cyan]PC Performance Optimizer[/bold cyan]\n"
        "[dim]Analyzing system and applying optimizations...[/dim]",
        border_style="cyan"
    ))
    
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            # Collect system metrics
            task1 = progress.add_task("[cyan]Collecting system metrics...", total=None)
            collector = SystemMetricsCollector()
            snapshot = collector.collect_snapshot()
            progress.update(task1, completed=True)
            
            # Display current system state
            if verbose:
                _display_system_metrics(snapshot)
            
            # Run optimizations
            task2 = progress.add_task("[cyan]Running optimizations...", total=None)
            orchestrator = OptimizationOrchestrator()
            
            # Select optimization mode
            if aggressive:
                session = orchestrator.run_aggressive_optimization(snapshot.to_dict())
            elif category != 'all':
                cat = OptimizationCategory[category.upper()]
                session = orchestrator.run_optimization(
                    snapshot.to_dict(),
                    categories=[cat],
                    dry_run=dry_run
                )
            else:
                session = orchestrator.run_safety_optimization(snapshot.to_dict())
            
            progress.update(task2, completed=True)
        
        # Display results
        _display_optimization_results(session, dry_run)
        
        if dry_run:
            console.print("\n[yellow]ℹ️  This was a dry run. No changes were made to your system.[/yellow]")
        else:
            console.print("\n[green]✅ Optimizations applied successfully![/green]")
            
    except Exception as e:
        console.print(f"\n[red]❌ Error: {str(e)}[/red]")
        if verbose:
            console.print_exception()
        sys.exit(1)


@cli.command()
@click.option('--detailed', '-d', is_flag=True, help='Show detailed metrics')
@click.option('--json', 'output_json', is_flag=True, help='Output as JSON')
def status(detailed: bool, output_json: bool):
    """
    Display current system performance metrics.
    
    Examples:
        status              # Show basic system metrics
        status --detailed   # Show detailed metrics
        status --json       # Output as JSON
    """
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Collecting system metrics...", total=None)
            collector = SystemMetricsCollector()
            snapshot = collector.collect_snapshot()
            progress.update(task, completed=True)
        
        if output_json:
            import json
            console.print_json(json.dumps(snapshot.to_dict(), indent=2))
        else:
            _display_system_metrics(snapshot, detailed=detailed)
            
    except Exception as e:
        console.print(f"\n[red]❌ Error: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.option('--limit', default=10, help='Number of recent sessions to show')
def history(limit: int):
    """
    Show optimization history and analytics.
    
    Examples:
        history            # Show last 10 optimization sessions
        history --limit 20 # Show last 20 sessions
    """
    try:
        orchestrator = OptimizationOrchestrator()
        sessions = orchestrator.get_optimization_history(limit=limit)
        
        if not sessions:
            console.print("[yellow]No optimization history found.[/yellow]")
            return
        
        table = Table(title="Optimization History", box=box.ROUNDED)
        table.add_column("Session ID", style="cyan")
        table.add_column("Time", style="green")
        table.add_column("Rules", justify="right")
        table.add_column("Success Rate", justify="right")
        table.add_column("Safety Score", justify="right")
        
        for session in sessions:
            table.add_row(
                session.session_id[:12],
                session.start_time.strftime("%Y-%m-%d %H:%M"),
                str(len(session.results)),
                f"{session.success_rate:.1f}%",
                f"{session.safety_score:.2f}"
            )
        
        console.print(table)
        
        # Show analytics
        analytics = orchestrator.get_optimization_analytics()
        console.print(f"\n[bold]Total Sessions:[/bold] {analytics['total_sessions']}")
        console.print(f"[bold]Average Success Rate:[/bold] {analytics['average_success_rate']:.1f}%")
        console.print(f"[bold]Average Safety Score:[/bold] {analytics['average_safety_score']:.2f}")
        
    except Exception as e:
        console.print(f"\n[red]❌ Error: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.option('--category', type=click.Choice(['cpu', 'memory', 'storage', 'all']), default='all')
def rules(category: str):
    """
    List available optimization rules.
    
    Examples:
        rules                # List all rules
        rules --category cpu # List only CPU rules
    """
    try:
        orchestrator = OptimizationOrchestrator()
        available = orchestrator.get_available_optimizations()
        
        table = Table(title="Available Optimization Rules", box=box.ROUNDED)
        table.add_column("Name", style="cyan")
        table.add_column("Category", style="green")
        table.add_column("Level", style="yellow")
        table.add_column("Priority", justify="right")
        table.add_column("Description")
        
        for rule in available['rules']:
            if category != 'all' and rule['category'] != category:
                continue
                
            level_color = {
                'low': 'green',
                'medium': 'yellow',
                'high': 'orange',
                'critical': 'red'
            }.get(rule['level'], 'white')
            
            table.add_row(
                rule['name'],
                rule['category'],
                f"[{level_color}]{rule['level']}[/{level_color}]",
                str(rule['priority']),
                rule['description'][:60] + "..." if len(rule['description']) > 60 else rule['description']
            )
        
        console.print(table)
        console.print(f"\n[bold]Total Rules:[/bold] {available['total_rules']}")
        
    except Exception as e:
        console.print(f"\n[red]❌ Error: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.option('--max', 'max_recommendations', default=5, help='Maximum recommendations to show')
def recommend(max_recommendations: int):
    """
    Get optimization recommendations based on current system state.
    
    Examples:
        recommend         # Get top 5 recommendations
        recommend --max 10 # Get top 10 recommendations
    """
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Analyzing system...", total=None)
            collector = SystemMetricsCollector()
            snapshot = collector.collect_snapshot()
            
            orchestrator = OptimizationOrchestrator()
            recommendations = orchestrator.get_recommended_optimizations(
                snapshot.to_dict(),
                max_recommendations=max_recommendations
            )
            progress.update(task, completed=True)
        
        if not recommendations:
            console.print("[green]✅ Your system is running optimally! No recommendations at this time.[/green]")
            return
        
        console.print(Panel.fit(
            f"[bold cyan]Found {len(recommendations)} Optimization Recommendations[/bold cyan]",
            border_style="cyan"
        ))
        
        for i, rec in enumerate(recommendations, 1):
            level_color = {
                'low': 'green',
                'medium': 'yellow',
                'high': 'orange',
                'critical': 'red'
            }.get(rec['level'], 'white')
            
            console.print(f"\n[bold]{i}. {rec['rule_name']}[/bold]")
            console.print(f"   Category: {rec['category']}")
            console.print(f"   Level: [{level_color}]{rec['level']}[/{level_color}]")
            console.print(f"   Priority: {rec['priority']}")
            console.print(f"   Description: {rec['description']}")
            
    except Exception as e:
        console.print(f"\n[red]❌ Error: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.option('--duration', default=60, help='Monitoring duration in seconds')
@click.option('--interval', default=5, help='Update interval in seconds')
def monitor(duration: int, interval: int):
    """
    Monitor system performance in real-time.
    
    Examples:
        monitor                      # Monitor for 60 seconds
        monitor --duration 300       # Monitor for 5 minutes
        monitor --interval 10        # Update every 10 seconds
    """
    console.print(Panel.fit(
        "[bold cyan]Real-Time System Monitor[/bold cyan]\n"
        f"[dim]Monitoring for {duration} seconds (updates every {interval}s)[/dim]",
        border_style="cyan"
    ))
    
    try:
        collector = SystemMetricsCollector()
        start_time = time.time()
        
        while time.time() - start_time < duration:
            snapshot = collector.collect_snapshot()
            
            # Clear screen and display metrics
            console.clear()
            _display_system_metrics(snapshot, detailed=False)
            
            console.print(f"\n[dim]Next update in {interval} seconds... (Ctrl+C to stop)[/dim]")
            time.sleep(interval)
            
        console.print("\n[green]✅ Monitoring completed.[/green]")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Monitoring stopped by user.[/yellow]")
    except Exception as e:
        console.print(f"\n[red]❌ Error: {str(e)}[/red]")
        sys.exit(1)


def _display_system_metrics(snapshot, detailed: bool = False):
    """Display system metrics in a formatted table."""
    table = Table(title="System Performance Metrics", box=box.ROUNDED)
    table.add_column("Metric", style="cyan", no_wrap=True)
    table.add_column("Value", style="green")
    table.add_column("Status", justify="center")
    
    # CPU metrics
    cpu_status = "🟢" if snapshot.cpu.usage_percent < 70 else "🟡" if snapshot.cpu.usage_percent < 90 else "🔴"
    table.add_row("CPU Usage", f"{snapshot.cpu.usage_percent:.1f}%", cpu_status)
    table.add_row("CPU Cores", str(snapshot.cpu.core_count), "ℹ️")
    
    # Memory metrics
    mem_status = "🟢" if snapshot.memory.percent_used < 70 else "🟡" if snapshot.memory.percent_used < 90 else "🔴"
    table.add_row("Memory Usage", f"{snapshot.memory.percent_used:.1f}%", mem_status)
    table.add_row("Total Memory", f"{snapshot.memory.total_bytes / (1024**3):.1f} GB", "ℹ️")
    
    # Disk metrics
    if snapshot.disk.partitions:
        for device, info in list(snapshot.disk.partitions.items())[:3]:  # Show first 3 partitions
            disk_status = "🟢" if info.percent_used < 80 else "🟡" if info.percent_used < 95 else "🔴"
            table.add_row(f"Disk {device}", f"{info.percent_used:.1f}%", disk_status)
    
    # Process count
    table.add_row("Processes", str(snapshot.process.total_processes), "ℹ️")
    
    console.print(table)
    
    if detailed:
        # Show top processes
        console.print("\n[bold]Top CPU Processes:[/bold]")
        for proc in snapshot.process.top_cpu_processes[:5]:
            console.print(f"  • {proc['name']}: {proc['cpu_percent']:.1f}%")
        
        console.print("\n[bold]Top Memory Processes:[/bold]")
        for proc in snapshot.process.top_memory_processes[:5]:
            console.print(f"  • {proc['name']}: {proc['memory_percent']:.1f}%")


def _display_optimization_results(session, dry_run: bool):
    """Display optimization results in a formatted table."""
    table = Table(title="Optimization Results", box=box.ROUNDED)
    table.add_column("Rule", style="cyan")
    table.add_column("Status", justify="center")
    table.add_column("Changes", style="green")
    table.add_column("Time (ms)", justify="right")
    
    for result in session.results:
        status = "✅" if result.success else "❌"
        changes = ", ".join(result.changes_made[:2]) if result.changes_made else "No changes"
        if len(result.changes_made) > 2:
            changes += f" (+{len(result.changes_made) - 2} more)"
        
        table.add_row(
            result.rule_name,
            status,
            changes[:60] + "..." if len(changes) > 60 else changes,
            f"{result.execution_time_ms:.1f}"
        )
    
    console.print(table)
    
    # Summary
    console.print(f"\n[bold]Summary:[/bold]")
    console.print(f"  • Total Rules Executed: {len(session.results)}")
    console.print(f"  • Success Rate: {session.success_rate:.1f}%")
    console.print(f"  • Safety Score: {session.safety_score:.2f}")
    console.print(f"  • Total Time: {session.total_execution_time_ms:.1f}ms")


if __name__ == '__main__':
    cli()
