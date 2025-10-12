# PC Performance Optimizer - Daily Automation Script (GitHub Version)
# This is a sanitized version for public repository - replace placeholders with your actual values

param(
    [switch]$DryRun,
    [string]$LogPath = "$env:USERPROFILE\pc-optimizer-daily.log",
    [switch]$EmailAlerts,
    [string]$EmailTo = "your-email@gmail.com"  # REPLACE WITH YOUR EMAIL
)

# Configuration
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir
$OptimizerPath = Join-Path $ProjectRoot "run_optimizer.py"

# Logging function
function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $LogMessage = "[$Timestamp] [$Level] $Message"
    Write-Host $LogMessage
    Add-Content -Path $LogPath -Value $LogMessage
}

# Email function (optional) - CONFIGURE YOUR CREDENTIALS
function Send-EmailAlert {
    param([string]$Subject, [string]$Body)

    if (-not $EmailAlerts) { return }

    try {
        $smtpServer = "smtp.gmail.com"
        $smtpPort = 587
        $username = "your-email@gmail.com"  # REPLACE WITH YOUR GMAIL ADDRESS
        $password = "your-app-password"     # REPLACE WITH YOUR GMAIL APP PASSWORD

        $message = New-Object System.Net.Mail.MailMessage
        $message.From = $username
        $message.To.Add($EmailTo)
        $message.Subject = $Subject
        $message.Body = $Body
        $message.IsBodyHtml = $true

        $smtp = New-Object System.Net.Mail.SmtpClient($smtpServer, $smtpPort)
        $smtp.EnableSsl = $true
        $smtp.Credentials = New-Object System.Net.NetworkCredential($username, $password)
        $smtp.Send($message)

        Write-Log "Email alert sent to $EmailTo"
    }
    catch {
        Write-Log "Failed to send email alert: $($_.Exception.Message)" "ERROR"
        Write-Log "Please configure your email credentials in the script" "WARN"
    }
}

# Main execution
try {
    Write-Log "Starting daily PC optimization"

    # Check if optimizer script exists
    if (-not (Test-Path $OptimizerPath)) {
        throw "Optimizer script not found at: $OptimizerPath"
    }

    # Build command arguments
    $arguments = @("run_optimizer.py", "optimize")
    if ($DryRun) {
        $arguments += "--dry-run"
    }

    Write-Log "Running optimization with arguments: $($arguments -join ' ')"

    # Execute optimization
    $startTime = Get-Date
    $process = Start-Process "python" -ArgumentList $arguments -WorkingDirectory $ProjectRoot -NoNewWindow -PassThru -Wait
    $endTime = Get-Date
    $duration = $endTime - $startTime

    if ($process.ExitCode -eq 0) {
        Write-Log "Optimization completed successfully in $($duration.TotalSeconds) seconds"

        # Get status for summary
        $statusOutput = & python (Join-Path $ProjectRoot "run_optimizer.py") status 2>$null

        # Send success email if enabled
        $emailBody = @"
<html>
<body>
<h2>PC Optimization Completed Successfully!</h2>

<p><strong>Duration:</strong> $($duration.TotalSeconds) seconds</p>
<p><strong>Time:</strong> $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")</p>

<h3>System Status:</h3>
<pre>
==================================================
$(($statusOutput -split "`n" | Where-Object { $_ -match "CPU Usage|Memory Usage|Total Processes|CPU Cores|Memory Total" } | ForEach-Object { $_.Trim() }) -join "`n")
</pre>

<h3>Optimization Results:</h3>
<pre>
Optimization completed successfully
</pre>

<hr>
<p>PC Performance Optimizer - Automated Daily Run</p>
</body>
</html>
"@

        Send-EmailAlert "PC Optimization Completed" $emailBody
    }
    else {
        Write-Log "Optimization failed with exit code: $($process.ExitCode)" "ERROR"

        # Send error email if enabled
        Send-EmailAlert "PC Optimization Failed" "Daily optimization failed with exit code: $($process.ExitCode)"
    }

    Write-Log "Daily optimization completed"
}
catch {
    Write-Log "Critical error in daily optimization: $($_.Exception.Message)" "ERROR"
    Send-EmailAlert "PC Optimization Critical Error" "Critical error in daily optimization: $($_.Exception.Message)"
    exit 1
}
