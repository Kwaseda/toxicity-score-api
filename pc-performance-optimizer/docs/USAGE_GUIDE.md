# PC Performance Optimizer - Complete Usage Guide

An intelligent PC performance optimization system that monitors system metrics, analyzes performance patterns, and automatically applies optimizations to improve your computer's performance.

## 🚀 Quick Start

### Prerequisites
- **Python 3.12+** installed
- **Windows PowerShell 5.1+** (for Windows-specific features)
- **Administrator privileges** for system optimizations

### Installation
```bash
# Clone the repository
git clone <repository-url>
cd pc-performance-optimizer

# Install dependencies
pip install -r requirements.txt
# or
poetry install
```

---

## 📋 Environment-Specific Usage

### 1. Windows PowerShell (Recommended for Windows Users)

#### Basic Commands
```powershell
# Navigate to project directory
cd "C:\Users\addod\pc-performance-optimizer"

# Check system status
python run_optimizer.py status

# Get optimization recommendations
python run_optimizer.py recommend

# Run optimizations (safe mode)
python run_optimizer.py optimize --dry-run

# Monitor for 2 minutes
python run_optimizer.py monitor --duration 120

# List all available rules
python run_optimizer.py rules

# Get help
python run_optimizer.py help
```

#### PowerShell Integration Tips
```powershell
# Create a function for quick access
function Optimize-PC {
    param([switch]$DryRun)
    if ($DryRun) {
        python run_optimizer.py optimize --dry-run
    } else {
        python run_optimizer.py optimize
    }
}

# Use the function
Optimize-PC -DryRun
```

### 2. Windows Command Prompt (CMD)

#### Basic Commands
```cmd
REM Navigate to project directory
cd C:\Users\addod\pc-performance-optimizer

REM Check system status
python run_optimizer.py status

REM Get recommendations
python run_optimizer.py recommend

REM Run safe optimizations
python run_optimizer.py optimize --dry-run

REM Monitor system
python run_optimizer.py monitor --duration 60

REM List rules
python run_optimizer.py rules
```

#### CMD Batch Script Example
Create `optimize.bat`:
```cmd
@echo off
cd /d "%~dp0"
python run_optimizer.py optimize --dry-run
pause
```

### 3. Bash (Linux/macOS/Cross-Platform)

#### Basic Commands
```bash
# Navigate to project directory
cd ~/pc-performance-optimizer

# Check status
python3 run_optimizer.py status

# Get recommendations
python3 run_optimizer.py recommend

# Run optimizations
python3 run_optimizer.py optimize --dry-run

# Monitor system
python3 run_optimizer.py monitor --duration 60

# List rules
python3 run_optimizer.py rules
```

#### Bash Alias Setup
Add to `~/.bashrc` or `~/.zshrc`:
```bash
# PC Optimizer aliases
alias pc-status='python3 ~/pc-performance-optimizer/run_optimizer.py status'
alias pc-recommend='python3 ~/pc-performance-optimizer/run_optimizer.py recommend'
alias pc-optimize='python3 ~/pc-performance-optimizer/run_optimizer.py optimize --dry-run'
alias pc-monitor='python3 ~/pc-performance-optimizer/run_optimizer.py monitor --duration 120'
```

### 4. VSCode/Windsurf (Code Editor Integration)

#### Terminal Integration
1. **Open Terminal in VSCode**: `Ctrl+` ` (Windows/Linux) or `Cmd+` ` (macOS)
2. **Navigate to Project**: `cd C:\Users\addod\pc-performance-optimizer` (adjust path)
3. **Run Commands**:
   ```bash
   python run_optimizer.py status
   python run_optimizer.py recommend
   python run_optimizer.py optimize --dry-run
   ```

#### VSCode Tasks Setup
Create `.vscode/tasks.json`:
```json
{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "PC Status",
            "type": "shell",
            "command": "python",
            "args": ["run_optimizer.py", "status"],
            "group": "build",
            "presentation": {
                "echo": true,
                "reveal": "always",
                "focus": false,
                "panel": "shared"
            }
        },
        {
            "label": "PC Optimize",
            "type": "shell",
            "command": "python",
            "args": ["run_optimizer.py", "optimize", "--dry-run"],
            "group": "build",
            "presentation": {
                "echo": true,
                "reveal": "always",
                "focus": false,
                "panel": "shared"
            }
        }
    ]
}
```

#### Keyboard Shortcuts
- **PC Status**: `Ctrl+Shift+P` → "Tasks: Run Task" → "PC Status"
- **PC Optimize**: `Ctrl+Shift+P` → "Tasks: Run Task" → "PC Optimize"

---

## 🎯 Advanced Usage

### Understanding Safety Scores

Each recommendation includes a **Safety Score** and **Risk Level**:

| Safety Score | Risk Level | Meaning |
|-------------|------------|---------|
| 0.90 (low) | Very safe | 90% safe, minimal risk |
| 0.70 (medium) | Moderately safe | 70% safe, low risk |
| 0.50 (high) | Higher risk | 50% safe, use caution |

**Rule of Thumb**: Start with "low" risk optimizations first.

### Optimization Categories

#### CPU Optimizations (5 Rules)
- **high_cpu_cleaner**: Manage high CPU processes
- **power_plan_optimizer**: Optimize power settings
- **background_process_optimizer**: Optimize background tasks
- **cpu_affinity_optimizer**: Optimize CPU core usage
- **startup_program_optimizer**: Disable unnecessary startup programs

#### Memory Optimizations (4 Rules)
- **memory_cleaner**: Clear caches and optimize memory
- **memory_leak_detector**: Find and fix memory leaks
- **virtual_memory_optimizer**: Optimize page file settings
- **memory_compression_optimizer**: Optimize memory compression

#### Storage & Network Optimizations (5 Rules)
- **storage_cleanup**: Clean temporary files and caches
- **indexing_optimizer**: Optimize Windows Search indexing
- **storage_sense_optimizer**: Configure automatic cleanup
- **disk_defragmentation**: Optimize disk drives
- **network_optimizer**: Improve network performance

---

## 🔄 Continuous Optimization Strategies

### 1. Automated Setup (Recommended)

#### Windows PowerShell Setup
```powershell
# Navigate to project directory
cd "C:\Users\addod\pc-performance-optimizer"

# Run the setup script
powershell -ExecutionPolicy Bypass -File scripts\setup_automation.ps1

# Verify task was created
schtasks /query /tn "PC Performance Optimizer Daily"
```

#### What Gets Set Up
- **Daily Task**: Runs at 9:00 AM every day
- **Safe Mode**: Uses `--dry-run` by default
- **Logging**: Saves results to `~\pc-optimizer-daily.log`
- **Admin Privileges**: Runs with highest privileges for system optimizations

#### Customization Options
```powershell
# Custom schedule time
powershell -ExecutionPolicy Bypass -File scripts\setup_automation.ps1 -ScheduleTime "06:00"

# Enable email alerts (configure email settings first)
powershell -ExecutionPolicy Bypass -File scripts\automate_daily.ps1 -EmailAlerts
```

### 2. Background Monitoring

#### PowerShell Background Job
```powershell
# Start continuous monitoring
$job = Start-Job -ScriptBlock {
    while ($true) {
        python run_optimizer.py status
        Start-Sleep -Seconds 300  # Every 5 minutes
    }
}

# Check status
Receive-Job $job
Stop-Job $job
```

#### Linux/macOS Background Process
```bash
# Start in background
nohup python3 run_optimizer.py monitor --duration 3600 > monitor.log 2>&1 &

# Check process
ps aux | grep python
```

### 3. Integration with Development Workflow

#### VSCode/Windsurf Integration
```json
// .vscode/settings.json
{
    "python.terminal.activateEnvironment": true,
    "files.associations": {
        "*.py": "python"
    }
}

// .vscode/launch.json for debugging
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "PC Optimizer",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/run_optimizer.py",
            "console": "integratedTerminal",
            "args": ["status"]
        }
    ]
}
```

### 4. Performance Alerts

#### Email Notifications (Python Script)
```python
import smtplib
from email.mime.text import MIMEText
import subprocess
import sys

def send_alert(recommendations):
    msg = MIMEText(f"PC Optimization Alert:\n\n{recommendations}")
    msg['Subject'] = "PC Performance Recommendations"
    msg['From'] = "your-email@gmail.com"
    msg['To'] = "your-email@gmail.com"

    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login("your-email@gmail.com", "your-password")
    server.send_message(msg)
    server.quit()

if __name__ == "__main__":
    result = subprocess.run([sys.executable, "run_optimizer.py", "recommend"],
                          capture_output=True, text=True)
    if result.returncode == 0:
        send_alert(result.stdout)
```

### 5. Dashboard Integration

#### Simple Web Dashboard (Flask)
```python
from flask import Flask, render_template
import subprocess

app = Flask(__name__)

@app.route('/')
def dashboard():
    status = subprocess.run(['python', 'run_optimizer.py', 'status'],
                           capture_output=True, text=True)
    recommendations = subprocess.run(['python', 'run_optimizer.py', 'recommend'],
                                   capture_output=True, text=True)

    return render_template('dashboard.html',
                         status=status.stdout,
                         recommendations=recommendations.stdout)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8080)
```

---

## 🛠️ Troubleshooting

### Common Issues

1. **"Python not found"**
   - Ensure Python is in PATH
   - Use `python3` on Linux/macOS

2. **"Permission denied"**
   - Run Command Prompt/PowerShell as Administrator
   - Use `sudo` on Linux/macOS

3. **"Module not found"**
   - Install dependencies: `pip install -r requirements.txt`

4. **Slow performance**
   - System under load - optimizations will adapt
   - Check for background processes

### Performance Optimization Tips

1. **Run during idle time**
   - Schedule for early morning or late night

2. **Use dry-run mode first**
   - Test all optimizations before applying

3. **Monitor resource usage**
   - Check CPU/memory before running intensive optimizations

4. **Update regularly**
   - Pull latest changes for bug fixes and improvements

---

## 📈 Best Practices for Daily Use

### Daily Routine
1. **Morning**: `python run_optimizer.py status` - Quick system check
2. **Midday**: `python run_optimizer.py recommend` - Check for optimizations
3. **Evening**: `python run_optimizer.py optimize --dry-run` - Safe optimization run

### Weekly Maintenance
1. **Full optimization**: `python run_optimizer.py optimize`
2. **Deep monitoring**: `python run_optimizer.py monitor --duration 300`
3. **Review logs**: Check for any issues or improvements

### Monthly Review
1. **Performance analysis**: Run tests and compare metrics
2. **Rule updates**: Check for new optimization rules
3. **System cleanup**: Full storage and memory optimization

---

## 🔗 Integration with Other Tools

### Development Workflow
- **VSCode Tasks**: Automate status checks before commits
- **Git Hooks**: Run optimizations before pushes
- **CI/CD**: Include in build pipelines

### System Administration
- **Active Directory**: Deploy via GPO on enterprise systems
- **SCCM**: Package for enterprise distribution
- **Monitoring Tools**: Integrate with PRTG, Nagios, etc.

### Gaming/Performance
- **Gaming Launchers**: Run before starting games
- **Streaming**: Optimize before live sessions
- **Content Creation**: Optimize before rendering/encoding

---

## 📚 Resources

- **GitHub Repository**: [PC Performance Optimizer](https://github.com/your-repo)
- **Documentation**: This guide and inline code comments
- **Issues**: Report bugs and request features
- **Discussions**: Community tips and tricks

---

## 🎯 Summary

This PC Performance Optimizer provides a comprehensive, safe, and efficient way to maintain your computer's performance. By integrating it into your daily routine through automation, code editors, and monitoring tools, you can ensure optimal performance at all times.

**Start simple**: Use the basic commands daily, then gradually add automation and monitoring as you become comfortable with the system.

**Remember**: Always use `--dry-run` mode first to understand what optimizations will be applied!
