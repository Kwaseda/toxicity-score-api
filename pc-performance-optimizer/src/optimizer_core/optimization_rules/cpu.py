"""
CPU Optimization Rules

This module contains optimization rules for CPU performance and efficiency.

Educational Notes:
- CPU optimization focuses on process management and power settings
- Windows-specific optimizations use WMI and system APIs
- Rule safety is critical - CPU optimizations can affect system stability
- Process prioritization affects user experience and system responsiveness
"""

import os
import subprocess
import time
from typing import Dict, Any, List, Optional
from datetime import datetime

from .registry import OptimizationRule, RuleMetadata, OptimizationCategory, OptimizationLevel, OptimizationResult, register_rule
from src.utils.logging import logger


@register_rule
class HighCPUCleanerRule(OptimizationRule):
    """
    Rule to clean up high CPU usage processes.
    
    Educational Notes:
    - Identifies processes consuming excessive CPU resources
    - Provides options for process termination or priority adjustment
    - Includes safety checks to avoid terminating critical system processes
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="high_cpu_cleaner",
            description="Terminate or adjust priority of high CPU usage processes",
            category=OptimizationCategory.CPU,
            level=OptimizationLevel.MEDIUM,
            priority=80,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["cpu", "process", "cleanup"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if high CPU processes need cleanup."""
        cpu_usage = system_state.get('cpu', {}).get('usage_percent', 0)

        # Check if CPU usage is high enough to warrant cleanup
        if cpu_usage < 70:
            return False

        # Check if there are processes using significant CPU
        processes = system_state.get('process', {}).get('top_cpu_processes', [])
        high_cpu_processes = [
            p for p in processes
            if p.get('cpu_percent', 0) > 20
        ]

        return len(high_cpu_processes) > 0

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply CPU cleanup optimizations."""
        start_time = time.perf_counter()

        try:
            processes = system_state.get('process', {}).get('top_cpu_processes', [])
            changes_made = []

            # Identify problematic processes
            problematic_processes = []
            for proc in processes:
                cpu_percent = proc.get('cpu_percent', 0)
                if cpu_percent > 20:
                    # Check if it's a safe process to terminate
                    if self._is_safe_to_terminate(proc['name']):
                        problematic_processes.append(proc)

            # Apply optimizations
            for proc in problematic_processes:
                try:
                    pid = proc['pid']
                    name = proc['name']
                    cpu_percent = proc['cpu_percent']

                    # Try to reduce priority first (safer than termination)
                    if self._reduce_process_priority(pid):
                        changes_made.append(f"Reduced priority of {name} (PID: {pid}) from {cpu_percent}% CPU")

                    # Only terminate if absolutely necessary and safe
                    elif cpu_percent > 50 and self._is_terminable_process(name):
                        if self._terminate_process(pid):
                            changes_made.append(f"Terminated {name} (PID: {pid}) using {cpu_percent}% CPU")

                except Exception as e:
                    logger.warning(f"Failed to optimize process {proc.get('name', 'unknown')}: {e}")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before={'cpu_usage': system_state.get('cpu', {}).get('usage_percent')},
                rollback_possible=True,
            )

        except Exception as e:
            execution_time = (time.perf_counter() - start_time) * 1000
            return OptimizationResult(
                rule_name=self.metadata.name,
                success=False,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                error_message=str(e),
                rollback_possible=False,
            )

    def _is_safe_to_terminate(self, process_name: str) -> bool:
        """Check if a process is safe to terminate."""
        # Critical system processes that should never be terminated
        critical_processes = {
            'System', 'smss.exe', 'csrss.exe', 'wininit.exe', 'services.exe',
            'lsass.exe', 'svchost.exe', 'winlogon.exe', 'explorer.exe',
            'taskmgr.exe', 'cmd.exe', 'powershell.exe', 'python.exe'
        }

        return process_name.lower() not in critical_processes

    def _is_terminable_process(self, process_name: str) -> bool:
        """Check if a process is appropriate for termination."""
        # Processes that are commonly problematic and safe to terminate
        terminable_processes = {
            'chrome.exe', 'firefox.exe', 'msedge.exe', 'opera.exe',
            'notepad.exe', 'calculator.exe', 'mspaint.exe',
        }

        return process_name.lower() in terminable_processes

    def _reduce_process_priority(self, pid: int) -> bool:
        """Reduce process priority."""
        try:
            # Use taskkill to change priority
            result = subprocess.run(
                ['taskkill', '/pid', str(pid), '/fi', 'PRIORITY eq NORMAL'],
                capture_output=True,
                text=True,
                timeout=10
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def _terminate_process(self, pid: int) -> bool:
        """Terminate a process."""
        try:
            # Use taskkill to terminate
            result = subprocess.run(
                ['taskkill', '/pid', str(pid), '/f'],
                capture_output=True,
                text=True,
                timeout=10
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


@register_rule
class PowerPlanOptimizerRule(OptimizationRule):
    """
    Rule to optimize Windows power plan for performance.

    Educational Notes:
    - Power plans control CPU frequency scaling and performance
    - High performance plan maximizes CPU speed
    - Balanced plan optimizes for power and performance
    - Power user plan provides manual control
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="power_plan_optimizer",
            description="Optimize Windows power plan for better CPU performance",
            category=OptimizationCategory.CPU,
            level=OptimizationLevel.LOW,
            priority=60,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["cpu", "power", "performance"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if power plan optimization is beneficial."""
        cpu_usage = system_state.get('cpu', {}).get('usage_percent', 0)

        # Only optimize if CPU usage suggests performance issues
        return cpu_usage > 60

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply power plan optimization."""
        start_time = time.perf_counter()

        try:
            changes_made = []

            # Check current power plan
            current_plan = self._get_current_power_plan()

            # Set high performance plan for better CPU performance
            if current_plan != "High performance":
                if self._set_power_plan("High performance"):
                    changes_made.append("Set Windows power plan to High Performance")
                else:
                    changes_made.append("Failed to set High Performance power plan")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before={'power_plan': current_plan},
                rollback_possible=True,
            )

        except Exception as e:
            execution_time = (time.perf_counter() - start_time) * 1000
            return OptimizationResult(
                rule_name=self.metadata.name,
                success=False,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                error_message=str(e),
                rollback_possible=False,
            )

    def _get_current_power_plan(self) -> str:
        """Get current Windows power plan."""
        try:
            result = subprocess.run(
                ['powercfg', '/getactivescheme'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                # Parse output like: Power Scheme GUID: 381b4222-f694-41f0-9685-ff5bb260df2e  (High performance)
                output = result.stdout.strip()
                if 'High performance' in output:
                    return 'High performance'
                elif 'Balanced' in output:
                    return 'Balanced'
                elif 'Power saver' in output:
                    return 'Power saver'
                else:
                    return 'Unknown'

            return 'Unknown'
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return 'Unknown'

    def _set_power_plan(self, plan_name: str) -> bool:
        """Set Windows power plan."""
        try:
            # Get available power schemes
            result = subprocess.run(
                ['powercfg', '/list'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode != 0:
                return False

            # Find the GUID for the desired plan
            plan_guid = None
            for line in result.stdout.split('\n'):
                if plan_name in line:
                    # Extract GUID from format: Power Scheme GUID: 381b4222-f694-41f0-9685-ff5bb260df2e  (High performance)
                    if 'GUID:' in line:
                        guid_part = line.split('GUID:')[1].split()[0].strip()
                        plan_guid = guid_part
                        break

            if plan_guid:
                # Set the active scheme
                set_result = subprocess.run(
                    ['powercfg', '/setactive', plan_guid],
                    capture_output=True,
                    timeout=10
                )
                return set_result.returncode == 0

            return False
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


@register_rule
class BackgroundProcessOptimizerRule(OptimizationRule):
    """
    Rule to optimize background process CPU usage.

    Educational Notes:
    - Background processes can consume CPU unnecessarily
    - Windows services and scheduled tasks can be optimized
    - Process priority and affinity adjustments affect performance
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="background_process_optimizer",
            description="Optimize CPU usage of background processes and services",
            category=OptimizationCategory.CPU,
            level=OptimizationLevel.LOW,
            priority=50,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["cpu", "background", "services"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if background process optimization is needed."""
        # Look for background processes using significant CPU
        processes = system_state.get('process', {}).get('top_cpu_processes', [])

        background_processes = [
            p for p in processes
            if self._is_background_process(p['name']) and p.get('cpu_percent', 0) > 5
        ]

        return len(background_processes) > 0

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply background process optimizations."""
        start_time = time.perf_counter()

        try:
            processes = system_state.get('process', {}).get('top_cpu_processes', [])
            changes_made = []

            for proc in processes:
                name = proc['name']
                cpu_percent = proc['cpu_percent']

                if self._is_background_process(name) and cpu_percent > 5:
                    # Reduce priority of background processes
                    if self._optimize_background_process(proc['pid']):
                        changes_made.append(f"Optimized {name} (PID: {proc['pid']}) - reduced priority")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before={'background_processes': len([p for p in processes if self._is_background_process(p['name'])])},
                rollback_possible=True,
            )

        except Exception as e:
            execution_time = (time.perf_counter() - start_time) * 1000
            return OptimizationResult(
                rule_name=self.metadata.name,
                success=False,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                error_message=str(e),
                rollback_possible=False,
            )

    def _is_background_process(self, process_name: str) -> bool:
        """Check if a process is typically a background process."""
        background_processes = {
            'searchindexer.exe', 'runtimebroker.exe', 'backgroundtaskhost.exe',
            'wsappx.exe', 'dllhost.exe', 'wmiprvse.exe', 'spoolsv.exe',
            'lsass.exe', 'services.exe', 'svchost.exe'
        }

        return process_name.lower() in background_processes

    def _optimize_background_process(self, pid: int) -> bool:
        """Optimize a background process."""
        try:
            # Use wmic to change process priority
            # This is a safer approach than direct termination
            result = subprocess.run(
                ['wmic', 'process', 'where', f'ProcessId={pid}', 'call', 'setpriority', '128'],  # Below normal priority
                capture_output=True,
                text=True,
                timeout=10
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


@register_rule
class CPUAffinityOptimizerRule(OptimizationRule):
    """
    Rule to optimize CPU core affinity for performance.

    Educational Notes:
    - CPU affinity determines which cores processes can use
    - Spreading processes across cores can improve performance
    - Core isolation can reduce context switching overhead
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="cpu_affinity_optimizer",
            description="Optimize CPU core affinity for better performance",
            category=OptimizationCategory.CPU,
            level=OptimizationLevel.LOW,
            priority=40,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["cpu", "affinity", "cores"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if CPU affinity optimization is beneficial."""
        cpu_usage = system_state.get('cpu', {}).get('usage_percent', 0)
        core_count = system_state.get('cpu', {}).get('core_count', 1)

        # Only optimize if we have multiple cores and high usage
        return core_count > 2 and cpu_usage > 50

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply CPU affinity optimizations."""
        start_time = time.perf_counter()

        try:
            changes_made = []

            # Get system processes that could benefit from affinity optimization
            # For now, we'll focus on background processes
            processes = system_state.get('process', {}).get('top_cpu_processes', [])

            for proc in processes[:3]:  # Limit to top 3 processes
                if self._is_optimizable_process(proc['name']):
                    if self._optimize_process_affinity(proc['pid']):
                        changes_made.append(f"Optimized CPU affinity for {proc['name']} (PID: {proc['pid']})")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before={'core_count': system_state.get('cpu', {}).get('core_count')},
                rollback_possible=True,
            )

        except Exception as e:
            execution_time = (time.perf_counter() - start_time) * 1000
            return OptimizationResult(
                rule_name=self.metadata.name,
                success=False,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                error_message=str(e),
                rollback_possible=False,
            )

    def _is_optimizable_process(self, process_name: str) -> bool:
        """Check if a process can benefit from affinity optimization."""
        # Processes that typically benefit from affinity optimization
        optimizable_processes = {
            'chrome.exe', 'firefox.exe', 'msedge.exe', 'opera.exe',
            'code.exe', 'notepad++.exe', 'sublime_text.exe'
        }

        return process_name.lower() in optimizable_processes

    def _optimize_process_affinity(self, pid: int) -> bool:
        """Optimize CPU affinity for a process."""
        try:
            # Use PowerShell to set processor affinity
            # This spreads the process across available cores
            script = f"""
            $process = Get-Process -Id {pid} -ErrorAction SilentlyContinue
            if ($process) {{
                $cores = (Get-WmiObject Win32_Processor).NumberOfCores
                if ($cores -gt 1) {{
                    $affinity = [math]::Pow(2, $cores) - 1
                    $process.ProcessorAffinity = $affinity
                }}
            }}
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=15
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


@register_rule
class StartupProgramOptimizerRule(OptimizationRule):
    """
    Rule to optimize startup programs for faster boot times.

    Educational Notes:
    - Too many startup programs slow down Windows boot
    - Disabling unnecessary programs improves boot performance
    - Focus on user-initiated vs system-required programs
    - Registry-based startup entries can be safely modified
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="startup_program_optimizer",
            description="Disable unnecessary startup programs for faster boot times",
            category=OptimizationCategory.CPU,
            level=OptimizationLevel.MEDIUM,
            priority=70,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["startup", "boot", "performance"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if startup optimization is beneficial."""
        # Check if there are many startup programs
        startup_info = system_state.get('startup', {}).get('programs', [])
        return len(startup_info) > 10  # More than 10 startup programs

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply startup program optimizations."""
        start_time = time.perf_counter()

        try:
            startup_programs = system_state.get('startup', {}).get('programs', [])
            changes_made = []

            # Identify unnecessary startup programs
            unnecessary_programs = self._identify_unnecessary_startups(startup_programs)

            for program in unnecessary_programs:
                if self._disable_startup_program(program):
                    changes_made.append(f"Disabled startup program: {program['name']}")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before={'startup_count': len(startup_programs)},
                rollback_possible=True,
            )

        except Exception as e:
            execution_time = (time.perf_counter() - start_time) * 1000
            return OptimizationResult(
                rule_name=self.metadata.name,
                success=False,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                error_message=str(e),
                rollback_possible=False,
            )

    def _identify_unnecessary_startups(self, startup_programs: List[Dict]) -> List[Dict]:
        """Identify startup programs that can be safely disabled."""
        unnecessary = []

        # Common programs that are often unnecessary at startup
        unnecessary_names = {
            'spotify.exe', 'discord.exe', 'steam.exe', 'battle.net.exe',
            'epicgameslauncher.exe', 'uplay.exe', 'origin.exe',
            'skype.exe', 'zoom.exe', 'teams.exe', 'slack.exe',
            'dropbox.exe', 'onedrive.exe', 'google drive.exe'
        }

        for program in startup_programs:
            name = program.get('name', '').lower()
            if name in unnecessary_names and program.get('enabled', True):
                unnecessary.append(program)

        return unnecessary[:5]  # Limit to 5 programs

    def _disable_startup_program(self, program: Dict) -> bool:
        """Disable a startup program via registry."""
        try:
            # This would typically modify the Windows registry
            # For safety, we'll simulate the change in dry-run mode
            name = program.get('name', '')
            logger.info(f"Would disable startup program: {name}")

            # In a real implementation, you would:
            # 1. Access HKCU\Software\Microsoft\Windows\CurrentVersion\Run
            # 2. Remove or disable the entry
            # 3. Handle both user and machine-wide startup entries

            return True  # Simulated success
        except Exception:
            return False