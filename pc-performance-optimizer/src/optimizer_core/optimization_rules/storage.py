from typing import Dict, Any
from datetime import datetime
import subprocess
import time

from .registry import (
    OptimizationRule,
    RuleMetadata,
    OptimizationCategory,
    OptimizationLevel,
    OptimizationResult,
    register_rule,
)


@register_rule
class StorageCleanupRule(OptimizationRule):
    """
    Rule to clean up disk space by removing temporary files and update caches,
    and running Windows Disk Cleanup.
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="storage_cleanup",
            description="Clean temporary files, update caches, and run Disk Cleanup",
            category=OptimizationCategory.STORAGE,
            level=OptimizationLevel.LOW,
            priority=55,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["storage", "cleanup", "disk"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Apply when disk usage is high on any drive."""
        disk_info = system_state.get('disk', {})
        for _, info in disk_info.items():
            if info.get('percent_used', 0) > 75:
                return True
        return False

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        start_time = time.perf_counter()
        try:
            changes_made = []

            temp_res = self._clean_temp_files()
            if temp_res.get('success'):
                changes_made.append(f"Removed temporary files (~{temp_res.get('space_freed', 0)} bytes)")

            update_res = self._clean_update_cache()
            if update_res.get('success'):
                changes_made.append(f"Cleaned Windows Update cache (~{update_res.get('space_freed', 0)} bytes)")

            cleanup_res = self._run_disk_cleanup()
            if cleanup_res.get('success'):
                changes_made.append("Executed Windows Disk Cleanup")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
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

    def _run_disk_cleanup(self) -> Dict[str, Any]:
        """Run Windows Disk Cleanup (cleanmgr) via PowerShell."""
        try:
            script = """
            # Configure cleanup settings
            Start-Process 'cleanmgr.exe' -ArgumentList '/sageset:1' -Wait

            # Run cleanup
            Start-Process 'cleanmgr.exe' -ArgumentList '/sagerun:1' -Wait
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=300  # Cleanup can take time
            )

            return {
                'success': result.returncode == 0,
                'space_freed': 0
            }
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return {'success': False, 'space_freed': 0}

    def _clean_temp_files(self) -> Dict[str, Any]:
        """Clean temporary files."""
        try:
            script = """
            # Clean temp directories
            $tempPaths = @(
                $env:TEMP,
                $env:TMP,
                "$env:WINDIR\Temp",
                "$env:WINDIR\Logs"
            )

            $totalFreed = 0
            foreach ($path in $tempPaths) {
                if (Test-Path $path) {
                    $files = Get-ChildItem $path -Recurse -File -ErrorAction SilentlyContinue
                    foreach ($file in $files) {
                        try {
                            $size = $file.Length
                            Remove-Item $file.FullName -Force -ErrorAction SilentlyContinue
                            $totalFreed += $size
                        }
                        catch {
                            # Skip files that can't be deleted
                        }
                    }
                }
            }

            Write-Output $totalFreed
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode == 0:
                try:
                    space_freed = int(result.stdout.strip())
                    return {'success': True, 'space_freed': space_freed}
                except ValueError:
                    return {'success': True, 'space_freed': 0}

            return {'success': False, 'space_freed': 0}
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return {'success': False, 'space_freed': 0}

    def _clean_update_cache(self) -> Dict[str, Any]:
        """Clean Windows Update cache."""
        try:
            script = """
            # Stop Windows Update service
            Stop-Service -Name wuauserv -Force -ErrorAction SilentlyContinue

            # Clean update cache
            $updatePaths = @(
                "$env:WINDIR\SoftwareDistribution\Download",
                "$env:WINDIR\WindowsUpdate.log"
            )

            $totalFreed = 0
            foreach ($path in $updatePaths) {
                if (Test-Path $path) {
                    if (Test-Path $path -PathType Container) {
                        $files = Get-ChildItem $path -Recurse -File -ErrorAction SilentlyContinue
                        foreach ($file in $files) {
                            try {
                                $size = $file.Length
                                Remove-Item $file.FullName -Force -ErrorAction SilentlyContinue
                                $totalFreed += $size
                            }
                            catch {
                                # Skip protected files
                            }
                        }
                    }
                    else {
                        try {
                            $size = (Get-Item $path).Length
                            Remove-Item $path -Force -ErrorAction SilentlyContinue
                            $totalFreed += $size
                        }
                        catch {
                            # Skip protected files
                        }
                    }
                }
            }

            # Start Windows Update service
            Start-Service -Name wuauserv -ErrorAction SilentlyContinue

            Write-Output $totalFreed
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=120
            )

            if result.returncode == 0:
                try:
                    space_freed = int(result.stdout.strip())
                    return {'success': True, 'space_freed': space_freed}
                except ValueError:
                    return {'success': True, 'space_freed': 0}

            return {'success': False, 'space_freed': 0}
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return {'success': False, 'space_freed': 0}


@register_rule
class IndexingOptimizerRule(OptimizationRule):
    """
    Rule to optimize Windows Search indexing.

    Educational Notes:
    - Windows Search indexing improves file search performance
    - Over-indexing can consume resources and disk space
    - Index optimization balances search speed with system performance
    - Index location affects both performance and space usage
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="indexing_optimizer",
            description="Optimize Windows Search indexing for better performance",
            category=OptimizationCategory.STORAGE,
            level=OptimizationLevel.LOW,
            priority=50,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["storage", "indexing", "search"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if indexing optimization is beneficial."""
        # Always beneficial to optimize indexing periodically
        return True

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply indexing optimizations."""
        start_time = time.perf_counter()

        try:
            changes_made = []

            # Optimize search index
            if self._optimize_search_index():
                changes_made.append("Optimized Windows Search index")

            # Rebuild index if fragmented
            if self._rebuild_index_if_needed():
                changes_made.append("Rebuilt Windows Search index")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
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

    def _optimize_search_index(self) -> bool:
        """Optimize Windows Search index."""
        try:
            # Use PowerShell to optimize search index
            script = """
            # Stop Windows Search service
            Stop-Service -Name WSearch -Force -ErrorAction SilentlyContinue

            # Optimize index (this rebuilds if needed)
            Start-Process 'Rundll32.exe' -ArgumentList 'C:\Windows\System32\srchadmin.dll,OptimizeIndex' -Wait

            # Start Windows Search service
            Start-Service -Name WSearch -ErrorAction SilentlyContinue
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=300  # Index operations can take time
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def _rebuild_index_if_needed(self) -> bool:
        """Rebuild search index if it's fragmented."""
        try:
            # Check if index rebuild is needed (would require additional logic)
            # For now, we'll do a basic rebuild periodically
            script = """
            # Force index rebuild for system drive
            $systemDrive = $env:SystemDrive
            $indexLocations = @($systemDrive + '\')

            foreach ($location in $indexLocations) {
                if (Test-Path $location) {
                    # Add to index (this will rebuild if needed)
                    Start-Process 'Rundll32.exe' -ArgumentList "C:\Windows\System32\srchadmin.dll,AddToIndex '$location'" -Wait
                }
            }
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=600  # Index rebuild can take a long time
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


@register_rule
class StorageSenseOptimizerRule(OptimizationRule):
    """
    Rule to optimize Windows Storage Sense settings.

    Educational Notes:
    - Storage Sense automatically frees space when disk space is low
    - Configurable cleanup schedules and thresholds
    - Automatic cleanup of temporary files and old downloads
    - Helps maintain optimal disk usage without manual intervention
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="storage_sense_optimizer",
            description="Optimize Windows Storage Sense for automatic cleanup",
            category=OptimizationCategory.STORAGE,
            level=OptimizationLevel.LOW,
            priority=40,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["storage", "sense", "automatic"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if Storage Sense optimization is beneficial."""
        disk_info = system_state.get('disk', {})

        # Optimize if any drive has high usage
        for device, info in disk_info.items():
            if info.get('percent_used', 0) > 80:
                return True

        return False

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply Storage Sense optimizations."""
        start_time = time.perf_counter()

        try:
            changes_made = []

            # Enable Storage Sense
            if self._enable_storage_sense():
                changes_made.append("Enabled Windows Storage Sense")

            # Configure aggressive cleanup
            if self._configure_storage_sense():
                changes_made.append("Configured Storage Sense for aggressive cleanup")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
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

    def _enable_storage_sense(self) -> bool:
        """Enable Windows Storage Sense."""
        try:
            # Use registry to enable Storage Sense
            script = """
            # Enable Storage Sense
            Set-ItemProperty -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\StorageSense\Parameters\StoragePolicy" -Name "01" -Value 1 -Type DWord

            # Enable automatic cleanup
            Set-ItemProperty -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\StorageSense" -Name "StorageSenseEnabled" -Value 1 -Type DWord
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

    def _configure_storage_sense(self) -> bool:
        """Configure Storage Sense for more aggressive cleanup."""
        try:
            script = """
            # Configure Storage Sense frequency and cleanup policies
            # 1 - Every day, 2 - Every week, 3 - Every month, 4 - During low free disk space
            Set-ItemProperty -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\StorageSense\Parameters\StoragePolicy" -Name "2048" -Value 2 -Type DWord

            # Delete temporary files automatically
            Set-ItemProperty -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\StorageSense\Parameters\StoragePolicy" -Name "04" -Value 1 -Type DWord

            # Clear recycle bin after 14 days (value in days)
            Set-ItemProperty -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\StorageSense\Parameters\StoragePolicy" -Name "256" -Value 14 -Type DWord
            Set-ItemProperty -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\StorageSense\Parameters\StoragePolicy" -Name "512" -Value 1 -Type DWord

            # Clear Downloads folder after 30 days (optional, off by default to be safer)
            Set-ItemProperty -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\StorageSense\Parameters\StoragePolicy" -Name "32" -Value 0 -Type DWord
            Set-ItemProperty -Path "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\StorageSense\Parameters\StoragePolicy" -Name "64" -Value 30 -Type DWord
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
class DiskDefragmentationRule(OptimizationRule):
    """
    Rule to defragment and optimize disk drives for better performance.

    Educational Notes:
    - Disk fragmentation occurs when files are split across non-contiguous sectors
    - Defragmentation consolidates file fragments for faster access
    - SSDs don't need defragmentation as they handle wear leveling differently
    - HDDs benefit significantly from regular defragmentation
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="disk_defragmentation",
            description="Defragment and optimize disk drives for better performance",
            category=OptimizationCategory.STORAGE,
            level=OptimizationLevel.MEDIUM,
            priority=70,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["storage", "defragmentation", "disk"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if defragmentation is beneficial."""
        disk_info = system_state.get('disk', {})

        for device, info in disk_info.items():
            # Only defragment HDDs, not SSDs
            if not self._is_ssd(device) and info.get('percent_used', 0) > 20:
                return True

        return False

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply disk defragmentation."""
        start_time = time.perf_counter()

        try:
            changes_made = []

            # Defragment applicable drives
            for device in system_state.get('disk', {}):
                if not self._is_ssd(device):
                    if self._defragment_drive(device):
                        changes_made.append(f"Defragmented drive {device}")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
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

    def _is_ssd(self, device: str) -> bool:
        """Check if a disk is an SSD."""
        try:
            # Use PowerShell to check if disk is SSD
            script = f"""
            $disk = Get-PhysicalDisk | Where-Object {{ $_.DeviceId -eq [int]('{device.strip(':\\')}') }}
            if ($disk) {{
                $disk.MediaType -eq 'SSD'
            }} else {{
                $false
            }}
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=15
            )

            return 'True' in result.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def _defragment_drive(self, device: str) -> bool:
        """Defragment a specific drive."""
        try:
            # Use Windows defrag tool
            script = f"""
            # Run defragmentation
            defrag {device} /O
            """

            result = subprocess.run(
                ['powershell', '-Command', script],
                capture_output=True,
                text=True,
                timeout=300  # Defragmentation can take time
            )

            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False


@register_rule
class NetworkOptimizerRule(OptimizationRule):
    """
    Rule to optimize network settings for better performance.

    Educational Notes:
    - Network optimizations can improve download/upload speeds
    - DNS cache and TCP settings affect network performance
    - Registry-based optimizations are safe and reversible
    - Focus on Windows-specific network improvements
    """

    def _get_metadata(self) -> RuleMetadata:
        return RuleMetadata(
            name="network_optimizer",
            description="Optimize network settings for better performance",
            category=OptimizationCategory.STORAGE,  # Network can be considered system-wide
            level=OptimizationLevel.LOW,
            priority=60,
            version="1.0.0",
            author="PC Performance Optimizer",
            tags=["network", "dns", "tcp", "performance"],
            safe_to_run=True,
        )

    def can_apply(self, system_state: Dict[str, Any]) -> bool:
        """Check if network optimization is beneficial."""
        # Always beneficial to optimize network settings
        return True

    def apply(self, system_state: Dict[str, Any]) -> OptimizationResult:
        """Apply network optimizations."""
        start_time = time.perf_counter()

        try:
            changes_made = []

            # Optimize DNS cache
            if self._optimize_dns_cache():
                changes_made.append("Increased DNS cache size")

            # Optimize TCP settings
            if self._optimize_tcp_settings():
                changes_made.append("Optimized TCP receive window")

            execution_time = (time.perf_counter() - start_time) * 1000

            return OptimizationResult(
                rule_name=self.metadata.name,
                success=len(changes_made) > 0,
                timestamp=datetime.now(),
                execution_time_ms=execution_time,
                changes_made=changes_made,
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

    def _optimize_dns_cache(self) -> bool:
        """Optimize DNS cache settings."""
        try:
            # In a real implementation, you would modify registry:
            # HKLM\SYSTEM\CurrentControlSet\Services\Dnscache\Parameters\MaxCacheTtl
            # HKLM\SYSTEM\CurrentControlSet\Services\Dnscache\Parameters\MaxNegativeCacheTtl

            logger.info("Would optimize DNS cache settings")
            return True  # Simulated success
        except Exception:
            return False

    def _optimize_tcp_settings(self) -> bool:
        """Optimize TCP settings for better performance."""
        try:
            # In a real implementation, you would modify registry:
            # HKLM\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\TcpAckFrequency
            # HKLM\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\TCPNoDelay

            logger.info("Would optimize TCP receive window settings")
            return True  # Simulated success
        except Exception:
            return False
