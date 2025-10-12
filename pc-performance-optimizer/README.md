# PC Performance Optimizer

An intelligent PC performance optimization system that monitors system metrics, analyzes performance patterns, and automatically applies optimizations to improve your computer's performance with automated scheduling and email notifications.

## Features

- **Real-time System Monitoring**: Continuous collection of CPU, memory, disk, and network metrics
- **Intelligent Optimization**: 14 rule-based optimizations across CPU, Memory, and Storage categories
- **Safety-First Design**: Pre-flight checks, rollback capability, and safety scoring system
- **Performance Analytics**: Track optimization impact and system improvements over time
- **Automated Scheduling**: Windows Task Scheduler integration for daily optimization runs
- **Email Notifications**: Receive formatted reports via Gmail with optimization results
- **CLI Interface**: Easy-to-use command-line interface for all operations
- **Comprehensive Testing**: 100% test coverage with performance benchmarks
- **Git-Ready Architecture**: Sanitized public versions for repository sharing

## Quick Start

### 1. Prerequisites

- Python 3.12 or later
- Windows PowerShell 5.1 or later (for Windows-specific optimizations)
- Git (for repository management)

### 2. Installation

```bash
# Clone the repository
git clone <your-private-repository-url>
cd pc-performance-optimizer

# Install dependencies
pip install -r requirements.txt

# Or use poetry if available
poetry install
```

### 3. Basic Usage

```bash
# View current system status
python run_optimizer.py status

# Get optimization recommendations
python run_optimizer.py recommend

# Run optimizations (safe dry-run mode)
python run_optimizer.py optimize --dry-run

# Monitor system for 60 seconds
python run_optimizer.py monitor --duration 60

# List all available optimization rules
python run_optimizer.py rules

# Get help with all commands
python run_optimizer.py help
```

## Repository Structure

### Public Files (Safe for Git)
```
├── requirements.txt                    # 📦 All dependencies with versions
├── scripts/automate_daily_public.ps1   # 🔧 Sanitized automation script
├── scripts/background_monitor_public.ps1 # 🔍 Sanitized monitoring script
├── scripts/setup_automation_public.ps1  # ⚙️ Sanitized setup script
├── docs/                              # 📚 Complete documentation
├── src/                               # 🏗️ Complete source code
├── README.md                          # 📖 This file
└── All other public files...
```

### Confidential Files (Excluded from Git)
- **Original scripts** with personal email addresses and passwords
- **Log files** that may contain sensitive data
- **Backup files** and temporary data

## Available Commands

### Core Commands

- **`status [--detailed]`**: Show current system status and metrics
- **`recommend`**: Display optimization recommendations with impact and safety scores
- **`optimize [--dry-run]`**: Run optimizations (use `--dry-run` for safe testing)
- **`monitor [--duration N]`**: Monitor system performance for N seconds (default: 60)
- **`rules`**: List all 14 available optimization rules
- **`help`**: Show command help and usage examples

### Optimization Categories

The system includes 14 intelligent optimization rules:

#### CPU Optimizations (5 Rules)
- **high_cpu_cleaner**: Terminate or adjust priority of high CPU usage processes
- **power_plan_optimizer**: Optimize Windows power plan for better CPU performance
- **background_process_optimizer**: Optimize CPU usage of background processes and services
- **cpu_affinity_optimizer**: Optimize CPU core affinity for better performance
- **startup_program_optimizer**: Disable unnecessary startup programs for faster boot times

#### Memory Optimizations (4 Rules)
- **memory_cleaner**: Clear system caches and optimize memory usage
- **memory_leak_detector**: Detect and resolve memory leaks in applications
- **virtual_memory_optimizer**: Optimize virtual memory (page file) settings
- **memory_compression_optimizer**: Optimize Windows memory compression settings

#### Storage & Network Optimizations (5 Rules)
- **storage_cleanup**: Clean temporary files, update caches, and run Disk Cleanup
- **indexing_optimizer**: Optimize Windows Search indexing for better performance
- **storage_sense_optimizer**: Optimize Windows Storage Sense for automatic cleanup
- **disk_defragmentation**: Defragment HDDs for better performance (SSD-aware)
- **network_optimizer**: Optimize network settings for better performance

## Automation Setup

### Daily Optimization Schedule

The system supports dual daily runs:

#### Morning Run (9:00 AM)
- **Silent optimization** using dry-run mode
- **No email notifications**
- **Quick system check**

#### Evening Run (6:00 PM)
- **Full optimization analysis** with email notifications
- **Detailed system status** and recommendations
- **Email sent** with formatted results

### Setup Instructions

```powershell
# 1. Configure email settings in scripts/automate_daily_public.ps1
# Replace placeholders with your Gmail credentials

# 2. Setup morning task (dry-run only)
powershell -ExecutionPolicy Bypass -File scripts/setup_automation_public.ps1

# 3. Setup evening task (with email)
powershell -ExecutionPolicy Bypass -File scripts/setup_automation_public.ps1 -TaskName "PC Performance Optimizer Evening" -ScheduleTime "18:00"

# 4. Verify tasks
schtasks /query | findstr "PC Performance"
```

## Email Notifications

### Configuration Required

1. **Edit `scripts/automate_daily_public.ps1`**:
   ```powershell
   $username = "your-email@gmail.com"  # Your Gmail address
   $password = "your-app-password"     # Your Gmail App Password
   $EmailTo = "your-email@gmail.com"   # Where to send notifications
   ```

2. **Get Gmail App Password**:
   - Enable 2FA on your Gmail account
   - Generate an App Password for "Mail"
   - Use this 16-character password in the script

### Email Format

```
PC Optimization Completed Successfully!

Duration: 12.1415642 seconds
Time: 2025-10-12 19:29:XX

System Status:
==================================================
CPU Usage: 72.4%
Memory Usage: 84.2%
Total Processes: 549
CPU Cores: 12
Memory Total: 31.9GB

Optimization Results:
Optimization completed successfully

---
PC Performance Optimizer - Automated Daily Run
```

## Safety and Recommendations

### Understanding Safety Scores

Each recommendation includes a **Safety Score** (0.50-0.90) and **Risk Level**:

- **Safety: 0.90 (low)** - Very safe (90% safe), minimal risk of issues
- **Safety: 0.70 (medium)** - Moderately safe (70% safe), low risk of problems
- **Safety: 0.50 (high)** - Higher risk (50% safe), use with caution

**Higher safety score = Lower risk**. Always start with "low" risk optimizations.

### Impact Scores

- **Impact**: Estimated performance improvement (0.0-1.0)
- Higher values indicate greater expected improvement

## Configuration

The optimizer uses intelligent defaults but can be configured through:

- **System State Analysis**: Automatically adapts to current CPU, memory, and disk usage
- **Rule Priorities**: Rules are prioritized by potential impact and safety
- **Safety Thresholds**: Built-in checks prevent risky optimizations
- **Email Settings**: Configurable notification preferences

## Performance

- **Optimization Time**: <15 seconds for complete runs
- **Rule Loading**: Efficient lazy initialization
- **Memory Usage**: Optimized for large rule sets
- **Test Coverage**: 100% with performance benchmarks
- **Email Delivery**: <5 seconds for notification sending

## Troubleshooting

### Common Issues

1. **"Module not found"**: Run `pip install -r requirements.txt`
2. **"Permission denied"**: Run PowerShell/Command Prompt as Administrator
3. **"Email not sending"**: Verify Gmail App Password and 2FA settings
4. **"Scheduled task not working"**: Check Task Scheduler permissions and script paths
5. **"Slow performance"**: System under load - optimizations will adapt
6. **"No recommendations"**: System already optimized or under extreme load

### Logs

- **Console Output**: Real-time status and error messages
- **Log Files**: `~/pc-optimizer-daily.log` for automation runs
- **Email Reports**: Detailed optimization results and system status

## Development

### Running Tests

```bash
# Run comprehensive test suite
python test_complete_system.py

# Expected output: 100% pass rate with performance <15s
```

### Code Quality

- **Type Safety**: Full type hints throughout codebase
- **Error Handling**: Graceful failure and recovery
- **Performance**: Optimized for speed and efficiency
- **Safety**: Built-in checks and rollback capability
- **Git Integration**: Sanitized versions for repository sharing

## Deployment

### For New Machines

1. **Clone Repository**:
   ```bash
   git clone <your-private-repo-url>
   cd pc-performance-optimizer
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Scripts**:
   - Edit `scripts/automate_daily_public.ps1` with your email credentials
   - Update any personal settings in public scripts

4. **Setup Automation**:
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/setup_automation_public.ps1
   ```

5. **Test Everything**:
   ```bash
   python run_optimizer.py status
   python run_optimizer.py optimize --dry-run
   ```

## License

This project is licensed under the MIT License.

## Support

For issues, feature requests, or questions:
- Check the `docs/` folder for detailed guides
- Review `USAGE_GUIDE.md` for comprehensive instructions
- Ensure you're using the public script versions for GitHub sharing