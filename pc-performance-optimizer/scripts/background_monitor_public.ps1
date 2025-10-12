# PC Performance Optimizer - Background Monitor (GitHub Version)
# This is a sanitized version for public repository - replace placeholders with your actual values

param(
    [int]$IntervalSeconds = 300,  # 5 minutes
    [int]$DurationHours = 24,     # 24 hours
    [string]$LogPath = "$env:USERPROFILE\pc-monitor.log",
    [switch]$EmailAlerts = $false
)

# Configuration
$EndTime = (Get-Date).AddHours($DurationHours)

# Logging function
function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $LogMessage = "[$Timestamp] [$Level] $Message"
    Write-Host $LogMessage
    Add-Content -Path $LogPath -Value $LogMessage
}

# Email function - CONFIGURE YOUR CREDENTIALS
function Send-EmailAlert {
    param([string]$Subject, [string]$Body)
    if (-not $EmailAlerts) { return }

    try {
        # Configure your email settings here
        $smtpServer = "smtp.gmail.com"
        $smtpPort = 587
        $username = "your-email@gmail.com"  # REPLACE WITH YOUR GMAIL ADDRESS
        $password = "your-app-password"     # REPLACE WITH YOUR GMAIL APP PASSWORD

        $message = New-Object System.Net.Mail.MailMessage
        $message.From = $username
        $message.To.Add("your-email@gmail.com")  # REPLACE WITH YOUR EMAIL
        $message.Subject = $Subject
        $message.Body = $Body

        $smtp = New-Object System.Net.Mail.SmtpClient($smtpServer, $smtpPort)
        $smtp.EnableSsl = $true
        $smtp.Credentials = New-Object System.Net.NetworkCredential($username, $password)
        $smtp.Send($message)

        Write-Log "Email alert sent"
    }
    catch {
        Write-Log "Failed to send email: $($_.Exception.Message)" "ERROR"
        Write-Log "Please configure your email credentials in the script" "WARN"
    }
}

Write-Log "Starting background PC monitoring for $DurationHours hours"
Write-Log "Check interval: $IntervalSeconds seconds"

try {
    while ((Get-Date) -lt $EndTime) {
        Write-Log "Running status check..."

        try {
            # Run status check
            $status = & python run_optimizer.py status 2>&1

            # Check for high CPU/memory usage
            if ($status -match "CPU.*(\d+)%.*Memory.*(\d+)%") {
                $cpuUsage = [int]$matches[1]
                $memoryUsage = [int]$matches[2]

                if ($cpuUsage -gt 80 -or $memoryUsage -gt 85) {
                    Write-Log "High resource usage detected - CPU: $cpuUsage%, Memory: $memoryUsage%" "WARNING"
                    Send-EmailAlert "High Resource Usage Alert" "CPU: $cpuUsage%, Memory: $memoryUsage%`n`nDetails:`n$status"
                }
            }

            Write-Log "Status check completed"
        }
        catch {
            Write-Log "Status check failed: $($_.Exception.Message)" "ERROR"
        }

        # Wait for next interval
        if ((Get-Date).AddSeconds($IntervalSeconds) -lt $EndTime) {
            Start-Sleep -Seconds $IntervalSeconds
        }
        else {
            break
        }
    }

    Write-Log "Background monitoring completed"
}
catch {
    Write-Log "Critical error in background monitoring: $($_.Exception.Message)" "ERROR"
    exit 1
}
