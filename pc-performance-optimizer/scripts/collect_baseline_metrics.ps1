# PC Performance Optimizer - Baseline Metrics Collection
# This script collects initial system performance metrics for baseline comparison

param(
    [switch]$Verbose,
    [int]$DurationMinutes = 5,
    [string]$OutputPath = "data\raw\baseline_metrics.json"
)

#Requires -Version 5.1

<#
.SYNOPSIS
    Collect baseline system performance metrics

.DESCRIPTION
    This script collects comprehensive system performance metrics including
    CPU, memory, disk, and network usage over a specified duration.
    The collected data serves as a baseline for optimization comparisons.

.PARAMETER Verbose
    Enable verbose output

.PARAMETER DurationMinutes
    Duration to collect metrics (default: 5 minutes)

.PARAMETER OutputPath
    Path to save collected metrics

.EXAMPLE
    .\collect_baseline_metrics.ps1 -Verbose -DurationMinutes 10

.NOTES
    Educational Notes:
    - Baseline metrics are crucial for measuring optimization effectiveness
    - Long-term collection provides trend analysis capabilities
    - JSON format enables easy integration with Python data processing
#>

# Import utility functions
function Write-Step {
    param([string]$Message)
    if ($Verbose) {
        Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] $Message" -ForegroundColor Green
    }
}

function Write-Info {
    param([string]$Message)
    if ($Verbose) {
        Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] $Message" -ForegroundColor Blue
    }
}

# Ensure output directory exists
$outputDir = Split-Path -Parent $OutputPath
if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
}

Write-Step "PC Performance Optimizer - Baseline Metrics Collection"
Write-Step "======================================================"

# Collection parameters
$samples = 60 * $DurationMinutes / 5  # Sample every 5 seconds
$sampleInterval = 5  # seconds

Write-Info "Collection duration: $DurationMinutes minutes"
Write-Info "Sample interval: $sampleInterval seconds"
Write-Info "Total samples: $samples"
Write-Info "Output path: $OutputPath"
Write-Host ""

# Initialize metrics collection
$metrics = @{
    collection_start = Get-Date -Format "o"
    system_info      = @{}
    samples          = @()
    summary          = @{}
}

# Collect system information
Write-Step "Collecting system information..."
try {
    $osInfo = Get-CimInstance -ClassName Win32_OperatingSystem
    $cpuInfo = Get-CimInstance -ClassName Win32_Processor
    $memoryInfo = Get-CimInstance -ClassName Win32_PhysicalMemory
    $diskInfo = Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DriveType=3"

    $metrics.system_info = @{
        computer_name          = $env:COMPUTERNAME
        os_name                = $osInfo.Caption
        os_version             = $osInfo.Version
        cpu_name               = $cpuInfo.Name
        cpu_cores              = $cpuInfo.NumberOfCores
        cpu_logical_processors = $cpuInfo.NumberOfLogicalProcessors
        total_memory_gb        = [math]::Round($memoryInfo.Capacity / 1GB, 2)
        disk_drives            = @($diskInfo.DeviceID)
    }

    Write-Info "System: $($metrics.system_info.os_name)"
    Write-Info "CPU: $($metrics.system_info.cpu_name)"
    Write-Info "Memory: $($metrics.system_info.total_memory_gb) GB"
    Write-Info "Drives: $($metrics.system_info.disk_drives -join ', ')"
}
catch {
    Write-Warning "Could not collect system information: $($_.Exception.Message)"
}

Write-Host ""
Write-Step "Starting metrics collection for $DurationMinutes minutes..."

# Progress tracking
$startTime = Get-Date
$sampleCount = 0

for ($i = 1; $i -le $samples; $i++) {
    $currentTime = Get-Date
    $elapsed = $currentTime - $startTime
    $progress = ($i / $samples) * 100

    Write-Progress -Activity "Collecting baseline metrics" -Status "Sample $i of $samples" -PercentComplete $progress

    $sample = @{
        timestamp       = $currentTime.ToString("o")
        elapsed_seconds = [math]::Round($elapsed.TotalSeconds, 2)
        cpu             = @{}
        memory          = @{}
        disk            = @{}
        network         = @{}
    }

    try {
        # CPU metrics
        $cpuUsage = Get-CimInstance -ClassName Win32_Processor | Measure-Object -Property LoadPercentage -Average
        $sample.cpu = @{
            usage_percent = [math]::Round($cpuUsage.Average, 2)
            cores         = @()
        }

        # Per-core CPU usage (if available)
        try {
            $perCoreUsage = Get-CimInstance -ClassName Win32_PerfFormattedData_PerfOS_Processor -Filter "Name <> '_Total'"
            $sample.cpu.cores = @($perCoreUsage | ForEach-Object { [math]::Round($_.PercentProcessorTime, 2) })
        }
        catch {
            # Fallback if per-core data is not available
        }

        # Memory metrics
        $memoryUsage = Get-CimInstance -ClassName Win32_OperatingSystem
        $totalMemory = $memoryUsage.TotalVisibleMemorySize
        $freeMemory = $memoryUsage.FreePhysicalMemory
        $usedMemory = $totalMemory - $freeMemory

        $sample.memory = @{
            total_mb      = [math]::Round($totalMemory / 1KB, 2)
            used_mb       = [math]::Round($usedMemory / 1KB, 2)
            free_mb       = [math]::Round($freeMemory / 1KB, 2)
            usage_percent = [math]::Round(($usedMemory / $totalMemory) * 100, 2)
        }

        # Disk metrics
        $diskMetrics = Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DriveType=3"
        $sample.disk = @{}
        foreach ($disk in $diskMetrics) {
            $totalSpace = $disk.Size
            $freeSpace = $disk.FreeSpace
            $usedSpace = $totalSpace - $freeSpace

            $sample.disk[$disk.DeviceID] = @{
                total_gb      = [math]::Round($totalSpace / 1GB, 2)
                used_gb       = [math]::Round($usedSpace / 1GB, 2)
                free_gb       = [math]::Round($freeSpace / 1GB, 2)
                usage_percent = [math]::Round(($usedSpace / $totalSpace) * 100, 2)
            }
        }

        # Network metrics (basic)
        try {
            $networkInterfaces = Get-CimInstance -ClassName Win32_PerfFormattedData_Tcpip_NetworkInterface
            $sample.network = @{}
            foreach ($interface in $networkInterfaces) {
                if ($interface.BytesReceivedPerSec -gt 0 -or $interface.BytesSentPerSec -gt 0) {
                    $sample.network[$interface.Name] = @{
                        bytes_received_per_sec   = $interface.BytesReceivedPerSec
                        bytes_sent_per_sec       = $interface.BytesSentPerSec
                        packets_received_per_sec = $interface.PacketsReceivedPerSec
                        packets_sent_per_sec     = $interface.PacketsSentPerSec
                    }
                }
            }
        }
        catch {
            # Network metrics may not be available on all systems
        }

        $metrics.samples += $sample
        $sampleCount++

        if ($Verbose) {
            Write-Info "Sample $i collected - CPU: $($sample.cpu.usage_percent)%, Memory: $($sample.memory.usage_percent)%"
        }
    }
    catch {
        Write-Warning "Failed to collect sample $i : $($_.Exception.Message)"
    }

    # Wait for next sample (except on last iteration)
    if ($i -lt $samples) {
        Start-Sleep -Seconds $sampleInterval
    }
}

Write-Progress -Activity "Collecting baseline metrics" -Completed

# Calculate summary statistics
Write-Step "Calculating summary statistics..."

$cpuUsages = $metrics.samples | ForEach-Object { $_.cpu.usage_percent } | Where-Object { $_ -ne $null }
$memoryUsages = $metrics.samples | ForEach-Object { $_.memory.usage_percent } | Where-Object { $_ -ne $null }

$metrics.summary = @{
    total_samples               = $sampleCount
    collection_duration_seconds = [math]::Round($elapsed.TotalSeconds, 2)
    cpu_usage                   = @{
        average = if ($cpuUsages.Count -gt 0) { [math]::Round(($cpuUsages | Measure-Object -Average).Average, 2) } else { 0 }
        min     = if ($cpuUsages.Count -gt 0) { [math]::Round(($cpuUsages | Measure-Object -Minimum).Minimum, 2) } else { 0 }
        max     = if ($cpuUsages.Count -gt 0) { [math]::Round(($cpuUsages | Measure-Object -Maximum).Maximum, 2) } else { 0 }
    }
    memory_usage                = @{
        average = if ($memoryUsages.Count -gt 0) { [math]::Round(($memoryUsages | Measure-Object -Average).Average, 2) } else { 0 }
        min     = if ($memoryUsages.Count -gt 0) { [math]::Round(($memoryUsages | Measure-Object -Minimum).Minimum, 2) } else { 0 }
        max     = if ($memoryUsages.Count -gt 0) { [math]::Round(($memoryUsages | Measure-Object -Maximum).Maximum, 2) } else { 0 }
    }
}

$metrics.collection_end = Get-Date -Format "o"

# Save metrics to file
Write-Step "Saving metrics to $OutputPath..."
try {
    $metrics | ConvertTo-Json -Depth 10 | Out-File -FilePath $OutputPath -Encoding UTF8
    Write-Info "Metrics saved successfully"
}
catch {
    Write-Error "Failed to save metrics: $($_.Exception.Message)"
    exit 1
}

# Display summary
Write-Host ""
Write-Step "Baseline metrics collection completed!"
Write-Host ""
Write-Host "Summary:"
Write-Host "  Collection duration: $($metrics.summary.collection_duration_seconds) seconds"
Write-Host "  Samples collected: $($metrics.summary.total_samples)"
Write-Host "  Average CPU usage: $($metrics.summary.cpu_usage.average)%"
Write-Host "  Average memory usage: $($metrics.summary.memory_usage.average)%"
Write-Host ""
Write-Host "Baseline file: $OutputPath"
Write-Host ""
Write-Host "Next steps:"
Write-Host "1. Review the collected metrics in $OutputPath"
Write-Host "2. Start the optimizer to begin monitoring and optimization"
Write-Host "3. Compare future metrics against this baseline"

Write-Step "Collection completed successfully!"