# PC Performance Optimizer Bootstrap Script
# This script sets up the development environment and initializes the application

param(
    [switch]$SkipDependencies,
    [switch]$SkipVirtualEnv,
    [switch]$Development,
    [string]$ConfigProfile = "default"
)

#Requires -Version 5.1

<#
.SYNOPSIS
    Bootstrap script for PC Performance Optimizer

.DESCRIPTION
    This script sets up the development environment, installs dependencies,
    configures the application, and optionally starts the optimizer service.

.PARAMETER SkipDependencies
    Skip the dependency installation step

.PARAMETER SkipVirtualEnv
    Skip virtual environment creation

.PARAMETER Development
    Set up for development (includes dev dependencies)

.PARAMETER ConfigProfile
    Configuration profile to use (default, gaming, developer, battery_saver)

.EXAMPLE
    .\bootstrap.ps1 -Development -ConfigProfile developer

.NOTES
    Educational Notes:
    - PowerShell scripts provide cross-platform automation
    - Parameter validation ensures correct usage
    - Error handling prevents partial setup failures
    - Logging provides visibility into the setup process
#>

# Import utility functions
function Write-Step {
    param([string]$Message)
    Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] WARNING: $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "[$((Get-Date).ToString('HH:mm:ss'))] ERROR: $Message" -ForegroundColor Red
}

function Test-Command {
    param([string]$Command)
    try {
        $null = Get-Command $Command -ErrorAction Stop
        return $true
    }
    catch {
        return $false
    }
}

# Script configuration
$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptRoot

# Check if running as administrator for system-level changes
function Test-Administrator {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

Write-Step "PC Performance Optimizer Bootstrap"
Write-Step "=================================="

# Verify Python installation
Write-Step "Checking Python installation..."
if (-not (Test-Command "python")) {
    Write-Error "Python is not installed or not in PATH"
    Write-Host "Please install Python 3.12 or later from https://python.org"
    exit 1
}

$pythonVersion = & python --version 2>&1
Write-Host "Found: $pythonVersion"

# Check Python version
$versionMatch = $pythonVersion | Select-String -Pattern "Python (\d+)\.(\d+)"
if ($versionMatch) {
    $major = [int]$versionMatch.Matches[0].Groups[1].Value
    $minor = [int]$versionMatch.Matches[0].Groups[2].Value

    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 12)) {
        Write-Error "Python 3.12 or later is required"
        exit 1
    }
}

# Check Poetry installation
Write-Step "Checking Poetry installation..."
if (-not (Test-Command "poetry")) {
    Write-Host "Installing Poetry..."

    # Install Poetry using official installer
    $poetryInstallScript = "https://install.python-poetry.org"
    try {
        Invoke-WebRequest -Uri $poetryInstallScript -UseBasicParsing | Invoke-Expression
    }
    catch {
        Write-Error "Failed to install Poetry"
        Write-Host "Please install Poetry manually: https://python-poetry.org/docs/#installation"
        exit 1
    }
}

$poetryVersion = & poetry --version 2>&1
Write-Host "Found: $poetryVersion"

# Create virtual environment if requested
if (-not $SkipVirtualEnv) {
    Write-Step "Setting up virtual environment..."
    try {
        & poetry env use python
        & poetry env info
    }
    catch {
        Write-Error "Failed to create virtual environment"
        exit 1
    }
}

# Install dependencies
if (-not $SkipDependencies) {
    Write-Step "Installing dependencies..."

    try {
        if ($Development) {
            & poetry install --with dev
        }
        else {
            & poetry install
        }
    }
    catch {
        Write-Error "Failed to install dependencies"
        Write-Host "Error: $($_.Exception.Message)"
        exit 1
    }
}

# Verify installation
Write-Step "Verifying installation..."
try {
    $pythonPath = & poetry run python -c "import sys; print(sys.executable)"
    Write-Host "Python executable: $pythonPath"

    # Test key imports
    & poetry run python -c "import psutil, pydantic, structlog; print('Core imports successful')"
}
catch {
    Write-Error "Installation verification failed"
    Write-Host "Error: $($_.Exception.Message)"
    exit 1
}

# Create necessary directories
Write-Step "Creating application directories..."
$directories = @(
    "data\raw",
    "data\processed",
    "data\models",
    "logs",
    "configs\profiles"
)

foreach ($dir in $directories) {
    $fullPath = Join-Path $ProjectRoot $dir
    if (-not (Test-Path $fullPath)) {
        New-Item -ItemType Directory -Path $fullPath -Force | Out-Null
        Write-Host "Created: $dir"
    }
}

# Configure Windows-specific settings
if ($ConfigProfile -eq "gaming" -or $ConfigProfile -eq "developer") {
    Write-Step "Configuring Windows performance settings..."

    # Set process priority (requires admin)
    if (Test-Administrator) {
        Write-Host "Running with administrator privileges - configuring system settings..."

        # Enable high performance power plan for gaming profile
        if ($ConfigProfile -eq "gaming") {
            try {
                $highPerfPlan = & powercfg -l | Where-Object { $_ -match "High performance" } | ForEach-Object { $_ -replace ".*GUID: ([a-f0-9-]+).*", '$1' }
                if ($highPerfPlan) {
                    & powercfg -setactive $highPerfPlan
                    Write-Host "Set High Performance power plan"
                }
            }
            catch {
                Write-Warning "Could not set High Performance power plan"
            }
        }
    }
    else {
        Write-Warning "Administrator privileges required for system performance settings"
    }
}

# Create default configuration if it doesn't exist
$configPath = Join-Path $ProjectRoot "configs\default.yaml"
if (-not (Test-Path $configPath)) {
    Write-Step "Creating default configuration..."
    try {
        & poetry run python -c "
from src.utils.config import create_default_config
create_default_config()
print('Default configuration created')
"
    }
    catch {
        Write-Error "Failed to create default configuration"
        exit 1
    }
}

# Apply profile configuration
if ($ConfigProfile -ne "default") {
    Write-Step "Applying profile: $ConfigProfile"
    try {
        & poetry run python -c "
import sys
sys.path.insert(0, 'src')
from utils.config import load_profile
settings = load_profile('$ConfigProfile')
print(f'Profile $ConfigProfile loaded successfully')
"
    }
    catch {
        Write-Warning "Profile '$ConfigProfile' not found, using default configuration"
    }
}

# Run tests if in development mode
if ($Development) {
    Write-Step "Running tests..."
    try {
        & poetry run pytest --version
        if ($LASTEXITCODE -eq 0) {
            & poetry run pytest tests/unit/ -v
        }
    }
    catch {
        Write-Warning "Tests failed or pytest not available"
    }
}

# Display setup summary
Write-Step "Setup complete!"
Write-Host ""
Write-Host "Project root: $ProjectRoot"
Write-Host "Python environment: $(& poetry run python --version)"
Write-Host "Profile: $ConfigProfile"
Write-Host "Development mode: $($Development.ToString())"
Write-Host ""

Write-Host "Next steps:"
Write-Host "1. Review configuration in configs/default.yaml"
Write-Host "2. Run 'poetry run python -m src.interfaces.cli --help' to see available commands"
Write-Host "3. Run 'poetry run python scripts/collect_baseline_metrics.ps1' to collect initial system data"
Write-Host "4. Start the optimizer with 'poetry run python -m src.interfaces.cli start'"
Write-Host ""

if (-not $Development) {
    Write-Host "For development setup, run: .\bootstrap.ps1 -Development"
}

Write-Step "Bootstrap completed successfully!"