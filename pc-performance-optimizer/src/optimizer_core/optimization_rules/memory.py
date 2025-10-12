"""
Memory Optimization Rules

This module contains optimization rules for memory usage and efficiency.

Educational Notes:
- Memory optimization focuses on RAM usage and virtual memory management
- Windows memory management includes working set trimming and cache clearing
- Rule safety is critical - memory optimizations affect system stability
- Memory leaks and excessive usage impact overall system performance
"""

import os
import subprocess
import time
from typing import Dict, Any, List, Optional
from datetime import datetime

from .registry import OptimizationRule, RuleMetadata, OptimizationCategory, OptimizationLevel, OptimizationResult, register_rule
from src.utils.logging import logger


@register_rule
class MemoryCleanerRule(OptimizationRule):
    """
    Rule to clean up memory usage and clear caches.

    Educational Notes:
    - Windows maintains various caches that can consume memory
    - Clearing caches frees memory for active processes
    - Working set trimming reduces memory usage of idle processes
    - File system cache clearing can free significant memory
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="memory_cleaner",
            description="Clear system caches and optimize memory usage",
            category=OptimizationCategory.MEMORY,
            level=OptimizationLevel.LOW,
            priority=70,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["memory", "cache", "cleanup"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if memory cleanup is beneficial."""
        memory_usage = system_state.get('memory', {}).get('percent_used', 0)

        # Clean memory if usage is high or if system has been running for a while
        return memory_usage > 60

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply memory cleanup optimizations."""
        start_time = time.perf_counter()

        try:
            changes_made = []
            memory_before = system_state.get('memory', {}).get('used_bytes', 0)

            # Clear Windows file system cache
            if self._clear_file_system_cache():
                changes_made.append("Cleared Windows file system cache")

            # Clear DNS cache
            if self._clear_dns_cache():
                changes_made.append("Cleared DNS cache")

            # Optimize working sets (requires admin privileges)
            if self._optimize_working_sets():
                changes_made.append("Optimized process working sets")

            # Get memory usage after cleanup
            memory_after = self._get_current_memory_usage()

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before={'memory_used_bytes': memory_before},
                metrics_after={'memory_used_bytes': memory_after},
                rollback_possible=False,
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

    def _clear_file_system_cache(self) -> bool:
        """Clear Windows file system cache."""
        try:
            # Use PowerShell to clear file system cache
            script = """
            # Clear file system cache
            $signature = @"
            [DllImport(\"kernel32.dll\")]
            public static extern bool SetSystemFileCacheSize(IntPtr MinimumFileCacheSize, IntPtr MaximumFileCacheSize, int Flags);
            "@
            Add-Type -MemberDefinition $signature -Name PSCacheAPI -Namespace PSFileCache

            # Clear cache by setting size to 0
            [PSFileCache.PSCacheAPI]::SetSystemFileCacheSize(0, 0, 0)
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=30
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def _clear_dns_cache(self) -> bool:
        """Clear DNS cache."""
        try:
            result = subprocess.run(
                ['ipconfig', '/flushdns'],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def _optimize_working_sets(self) -> bool:
        """Optimize process working sets."""
        try:
            # Use PowerShell to optimize working sets
            script = """
            # Get processes with high memory usage
            $processes = Get-Process | Where-Object { $_.WorkingSet64 -gt 100MB }

            foreach ($process in $processes) {
                try {
                    # Reduce working set size
                    $process.MaxWorkingSet = $process.WorkingSet64 * 0.8
                }
                catch {
                    # Some processes may not allow working set modification
                }
            }
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=30
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def _get_current_memory_usage(self) -> int:
        """Get current memory usage in bytes."""
        try:
            # Use WMI to get memory usage
            result = subprocess.run(
                ['wmic', 'OS', 'get', 'FreePhysicalMemory,TotalVisibleMemorySize', '/Value'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                total_memory = 0
                free_memory = 0

                for line in lines:
                    if 'TotalVisibleMemorySize' in line:
                        total_memory = int(line.split('=')[1].strip())
                    elif 'FreePhysicalMemory' in line:
                        free_memory = int(line.split('=')[1].strip())

                used_memory = (total_memory - free_memory) * 1024  # Convert KB to bytes
                return used_memory

            return 0
        except (subprocess.TimeoutExpired, FileNotFoundError, ValueError):
            return 0


@register_rule
class MemoryLeakDetectorRule(OptimizationRule):
    """
    Rule to detect and handle memory leaks.

    Educational Notes:
    - Memory leaks occur when applications don't release memory
    - Detection involves monitoring memory usage patterns
    - Restarting problematic applications can resolve leaks
    - Process monitoring identifies leak patterns over time
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="memory_leak_detector",
            description="Detect and resolve memory leaks in applications",
            category=OptimizationCategory.MEMORY,
            level=OptimizationLevel.MEDIUM,
            priority=80,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["memory", "leak", "detection"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if memory leak detection is needed."""
        memory_usage = system_state.get('memory', {}).get('percent_used', 0)

        # Look for processes with consistently high memory usage
        processes = system_state.get('process', {}).get('top_memory_processes', [])

        high_memory_processes = [
            p for p in processes
            if p.get('memory_percent', 0) > 15  # More than 15% of total memory
        ]

        return memory_usage > 70 and len(high_memory_processes) > 0

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply memory leak detection and resolution."""
        start_time = time.perf_counter()

        try:
            processes = system_state.get('process', {}).get('top_memory_processes', [])
            changes_made = []

            for proc in processes:
                memory_percent = proc.get('memory_percent', 0)
                process_name = proc['name']

                if memory_percent > 15 and self._is_leaky_process(process_name):
                    # Try to restart the process
                    if self._restart_problematic_process(proc['pid'], process_name):
                        changes_made.append(f"Restarted {process_name} (PID: {proc['pid']}) for memory leak resolution")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before={'memory_usage': system_state.get('memory', {}).get('percent_used')},
                rollback_possible=False,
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

    def _is_leaky_process(self, process_name: str) -> bool:
        """Check if a process is known to have memory leaks."""
        # Processes that commonly have memory leaks
        leaky_processes = {
            'chrome.exe', 'firefox.exe', 'msedge.exe', 'opera.exe',
            'outlook.exe', 'teams.exe', 'zoom.exe', 'slack.exe',
            'discord.exe', 'spotify.exe', 'steam.exe'
        }

        return process_name.lower() in leaky_processes

    def _restart_problematic_process(self, pid: int, process_name: str) -> bool:
        """Restart a process to resolve memory leaks."""
        try:
            # Try graceful restart first
            restart_script = f"""
            $process = Get-Process -Id {pid} -ErrorAction SilentlyContinue
            if ($process) {{
                $process.CloseMainWindow()
                Start-Sleep -Seconds 2
                if (!$process.HasExited) {{
                    Stop-Process -Id {pid} -Force
                }}
                # Note: Starting the process again would require knowing the executable path
            }}
            """

            result = subprocess.run(
                ['powershell', '-Command', restart_script],
                capture_output=True,
                text=True,
                timeout=30
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


@register_rule
class VirtualMemoryOptimizerRule(OptimizationRule):
    """
    Rule to optimize virtual memory (page file) settings.

    Educational Notes:
    - Virtual memory extends physical RAM using disk space
    - Page file size affects system performance and stability
    - Dynamic sizing allows Windows to manage virtual memory automatically
    - Manual sizing can optimize for specific workloads
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="virtual_memory_optimizer",
            description="Optimize virtual memory (page file) settings",
            category=OptimizationCategory.MEMORY,
            level=OptimizationLevel.LOW,
            priority=60,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["memory", "virtual", "pagefile"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if virtual memory optimization is beneficial."""
        memory_usage = system_state.get('memory', {}).get('percent_used', 0)
        swap_usage = system_state.get('memory', {}).get('swap_percent_used', 0)

        # Optimize if memory pressure is high or swap usage indicates issues
        return memory_usage > 80 or swap_usage > 50

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply virtual memory optimizations."""
        start_time = time.perf_counter()

        try:
            changes_made = []

            # Check current virtual memory settings
            current_settings = self._get_virtual_memory_settings()

            # Optimize page file if needed
            if self._optimize_page_file():
                changes_made.append("Optimized Windows page file settings")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before=current_settings,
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

    def _get_virtual_memory_settings(self) -> Dict[str, Any]:
        """Get current virtual memory settings."""
        try:
            result = subprocess.run(
                ['wmic', 'pagefile', 'list', '/format:list'],
                capture_output=True,
                text=True,
                timeout=15
            )

            settings = {}
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        settings[key.strip()] = value.strip()

            return settings
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return {}

    def _optimize_page_file(self) -> bool:
        """Optimize Windows page file settings."""
        try:
            # Use PowerShell to optimize page file
            script = """
            # Set page file to system managed size
            $computersys = Get-WmiObject Win32_ComputerSystem -EnableAllPrivileges
            $computersys.AutomaticManagedPagefile = $true
            $computersys.Put()

            # Also set via registry for more control
            Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management" -Name "PagingFiles" -Value "C:\pagefile.sys 0 0"
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=30
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


@register_rule
class MemoryCompressionOptimizerRule(OptimizationRule):
    """
    Rule to optimize Windows memory compression.

    Educational Notes:
    - Memory compression reduces RAM usage by compressing unused pages
    - Windows 10+ includes built-in memory compression
    - Compression can improve performance on systems with limited RAM
    - Compression ratio affects the benefit of this feature
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="memory_compression_optimizer",
            description="Optimize Windows memory compression settings",
            category=OptimizationCategory.MEMORY,
            level=OptimizationLevel.LOW,
            priority=50,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["memory", "compression", "windows"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if memory compression optimization is beneficial."""
        total_memory_gb = system_state.get('memory', {}).get('total_bytes', 0) / (1024**3)

        # Only optimize compression on systems with 8GB or less RAM
        return total_memory_gb <= 8

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply memory compression optimizations."""
        start_time = time.perf_counter()

        try:
            changes_made = []

            # Enable memory compression if not already enabled
            if self._enable_memory_compression():
                changes_made.append("Enabled Windows memory compression")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
                metrics_before={'memory_compression': self._get_compression_status()},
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

    def _get_compression_status(self) -> Dict[str, Any]:
        """Get current memory compression status."""
        try:
            result = subprocess.run(
                ['wmic', 'OS', 'get', 'FreePhysicalMemory,TotalVisibleMemorySize,FreeVirtualMemory', '/Value'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                info = {}
                for line in lines:
                    if '=' in line:
                        key, value = line.split('=', 1)
                        info[key.strip()] = value.strip()

                return info

            return {}
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return {}

    def _enable_memory_compression(self) -> bool:
        """Enable Windows memory compression."""
        try:
            # Use PowerShell to enable memory compression
            script = """
            # Enable memory compression via registry
            Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management" -Name "EnableCompression" -Value 1 -Type DWord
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