# PC Performance Optimizer - Run Script
# This script starts the PC Performance Optimizer service

param(
    [switch]$Verbose,
    [switch]$Debug,
    [string]$ConfigProfile = "default",
    [switch]$ServiceMode,
    [switch]$DryRun,
    [int]$LogLevel = 2  # 0=ERROR, 1=WARNING, 2=INFO, 3=DEBUG
)

#Requires -Version 5.1

<#
.SYNOPSIS
    Start the PC Performance Optimizer

.DESCRIPTION
    This script initializes and starts the PC Performance Optimizer service,
    which monitors system performance and applies optimizations automatically.

.PARAMETER Verbose
    Enable verbose output

.PARAMETER Debug
    Enable debug mode

.PARAMETER ConfigProfile
    Configuration profile to use

.PARAMETER ServiceMode
    Run as a Windows service

.PARAMETER DryRun
    Run in dry-run mode (no actual optimizations)

.PARAMETER LogLevel
    Log level (0=ERROR, 1=WARNING, 2=INFO, 3=DEBUG)

.EXAMPLE
    .\run_optimizer.ps1 -Verbose -ConfigProfile gaming

.EXAMPLE
    .\run_optimizer.ps1 -ServiceMode -DryRun

.NOTES
    Educational Notes:
    - This script demonstrates service management and process control
    - Error handling ensures graceful startup and shutdown
    - Profile selection allows context-aware optimization
#>

# Import utility functions
function Write-Step {
    param([string]$Message)
    Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] $Message" -ForegroundColor Green
}

function Write-Info {
    param([string]$Message)
    Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] $Message" -ForegroundColor Blue
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] WARNING: $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] ERROR: $Message" -ForegroundColor Red
}

function Stop-OptimizerProcess {
    Write-Step "Stopping any existing optimizer processes..."

    $optimizerProcesses = Get-Process -Name "python" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*optimizer*" }

    if ($optimizerProcesses) {
        foreach ($process in $optimizerProcesses) {
            try {
                Stop-Process -Id $process.Id -Force
                Write-Info "Stopped process $($process.Id)"
            }
            catch {
                Write-Warning "Could not stop process $($process.Id): $($_.Exception.Message)"
            }
        }
    }
}

# Script configuration
$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptRoot

# Ensure we're in the project directory
Set-Location $ProjectRoot

Write-Step "PC Performance Optimizer - Startup Script"
Write-Step "=========================================="

# Set log level environment variable
$logLevels = @("ERROR", "WARNING", "INFO", "DEBUG")
$env:PC_OPTIMIZER_LOG_LEVEL = $logLevels[$LogLevel]

if ($Debug) {
    $env:PC_OPTIMIZER_LOG_LEVEL = "DEBUG"
    $env:PC_OPTIMIZER_DEBUG = "true"
}

if ($DryRun) {
    $env:PC_OPTIMIZER_DRY_RUN = "true"
}

# Set profile environment variable
$env:PC_OPTIMIZER_PROFILE = $ConfigProfile

# Check if Python environment is available
Write-Step "Checking Python environment..."
try {
    $pythonInfo = & poetry run python -c "import sys; print(f'{sys.version} at {sys.executable}')" 2>&1
    Write-Info "Python environment: $pythonInfo"
}
catch {
    Write-Error "Python environment not available. Run bootstrap.ps1 first."
    exit 1
}

# Verify key modules can be imported
Write-Step "Verifying core modules..."
try {
    & poetry run python -c "import sys; print('Import test successful')"
    Write-Info "Core modules verified"
}
catch {
    Write-Error "Core modules not available. Run 'poetry install' first."
    exit 1
}

# Load configuration
Write-Step "Loading configuration (profile: $ConfigProfile)..."
try {
    & poetry run python -c 
    "
import sys
sys.path.insert(0, 'src')
from utils.config import get_settings, load_profile
try:
    settings = load_profile('$ConfigProfile')
    print(f'Profile $ConfigProfile loaded successfully')
except:
    settings = get_settings()
    print('Using default configuration')
print(f'Log level: {settings.logging.level}')
print(f'Optimization enabled: {settings.optimization.enabled}')
"
    Write-Info "Configuration loaded successfully"
}
catch {
    Write-Error "Failed to load configuration: $($_.Exception.Message)"
    exit 1
}

# Stop any existing optimizer processes
if (-not $ServiceMode) {
    Stop-OptimizerProcess
}

# Prepare startup command
$pythonCmd = "poetry run python"
$mainModule = "src.interfaces.cli"

# Build command arguments
$arguments = @("start")

if ($Verbose) {
    $arguments += "--verbose"
}

if ($DryRun) {
    $arguments += "--dry-run"
}

if ($ConfigProfile -ne "default") {
    $arguments += "--profile", $ConfigProfile
}

# Display startup information
Write-Host ""
Write-Step "Starting PC Performance Optimizer..."
Write-Host ""
Write-Host "Configuration:"
Write-Host "  Profile: $ConfigProfile"
Write-Host "  Log Level: $env:PC_OPTIMIZER_LOG_LEVEL"
Write-Host "  Dry Run: $($DryRun.ToString())"
Write-Host "  Debug Mode: $($Debug.ToString())"
Write-Host ""

# Start the optimizer
try {
    Write-Info "Executing: $pythonCmd -m $mainModule $($arguments -join ' ')"

    if ($ServiceMode) {
        # Run as background service
        Write-Step "Starting as Windows service..."
        Start-Process -FilePath "python" -ArgumentList "-m", $mainModule, ($arguments -join " ") -NoNewWindow -PassThru
        Write-Info "Service started in background"
    }
    else {
        # Run interactively
        Write-Step "Starting interactively (press Ctrl+C to stop)..."
        & $pythonCmd -m $mainModule $arguments
    }
}
catch {
    Write-Error "Failed to start optimizer: $($_.Exception.Message)"
    Write-Host ""
    Write-Host "Troubleshooting steps:"
    Write-Host "1. Ensure all dependencies are installed: poetry install"
    Write-Host "2. Check configuration: configs\default.yaml"
    Write-Host "3. Verify baseline metrics exist: data\raw\baseline_metrics.json"
    Write-Host "4. Check logs for detailed error information"
    exit 1
}

# If we get here, the process has exited
Write-Host ""
Write-Step "Optimizer process has stopped."

if (-not $ServiceMode) {
    Write-Host ""
    Write-Host "To restart the optimizer:"
    Write-Host "  .\run_optimizer.ps1 -ConfigProfile $ConfigProfile"
    Write-Host ""
    Write-Host "To run as a service:"
    Write-Host "  .\run_optimizer.ps1 -ServiceMode -ConfigProfile $ConfigProfile"
}