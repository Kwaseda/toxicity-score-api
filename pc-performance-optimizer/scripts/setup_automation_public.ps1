# PC Performance Optimizer - Setup Automation Script (GitHub Version)
# This is a sanitized version for public repository - no confidential data

param(
    [string]$TaskName = "PC Performance Optimizer Daily",
    [string]$ScriptPath = "$PSScriptRoot\automate_daily_public.ps1",  # Use public version
    [string]$ScheduleTime = "09:00",  # 9 AM
    [switch]$Force = $false
)

# Check if script exists
if (-not (Test-Path $ScriptPath)) {
    Write-Host "❌ Automation script not found at: $ScriptPath" -ForegroundColor Red
    Write-Host "Please ensure automate_daily_public.ps1 exists in the scripts folder" -ForegroundColor Yellow
    exit 1
}

# Check if task already exists
$existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existingTask -and -not $Force) {
    Write-Host "⚠️  Task '$TaskName' already exists. Use -Force to overwrite." -ForegroundColor Yellow
    exit 1
}

try {
    Write-Host "🔧 Setting up automated daily optimization..." -ForegroundColor Green

    # Remove existing task if Force is specified
    if ($existingTask -and $Force) {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        Write-Host "   Removed existing task" -ForegroundColor Yellow
    }

    # Create the scheduled task action
    $action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-ExecutionPolicy Bypass -File `"$ScriptPath`" -DryRun" -WorkingDirectory (Split-Path $ScriptPath -Parent)

    # Create the trigger (daily at specified time)
    $trigger = New-ScheduledTaskTrigger -Daily -At $ScheduleTime

    # Create settings (allow on batteries, don't stop if going on batteries)
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

    # Register the task
    Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -User $env:USERNAME -RunLevel Highest -Description "Automated daily PC performance optimization"

    Write-Host "✅ Task '$TaskName' created successfully!" -ForegroundColor Green
    Write-Host "   📅 Schedule: Daily at $ScheduleTime" -ForegroundColor Cyan
    Write-Host "   🛡️  Safety: Uses --dry-run mode by default" -ForegroundColor Cyan
    Write-Host "   📧 Email alerts: Disabled (configure in script if needed)" -ForegroundColor Cyan

    Write-Host ""
    Write-Host "🔍 To view the task:" -ForegroundColor Yellow
    Write-Host "   schtasks /query /tn `"$TaskName`"" -ForegroundColor Gray

    Write-Host ""
    Write-Host "🛠️  To modify the task:" -ForegroundColor Yellow
    Write-Host "   Edit the script: $ScriptPath" -ForegroundColor Gray
    Write-Host "   Update schedule: Edit trigger in Task Scheduler" -ForegroundColor Gray

    Write-Host ""
    Write-Host "📋 Task Details:" -ForegroundColor Cyan
    Write-Host "   Script: $ScriptPath" -ForegroundColor Gray
    Write-Host "   Runs as: $env:USERNAME (Administrator)" -ForegroundColor Gray
    Write-Host "   Working Directory: $(Split-Path $ScriptPath -Parent)" -ForegroundColor Gray

}
catch {
    Write-Host "❌ Failed to create scheduled task: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
