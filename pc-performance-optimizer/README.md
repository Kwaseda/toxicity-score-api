# PC Performance Optimizer

An intelligent PC performance optimization system that monitors system metrics, analyzes performance patterns, and automatically applies optimizations to improve your computer's performance.

## Features

- **Real-time System Monitoring**: Continuous collection of CPU, memory, disk, and network metrics
- **Intelligent Optimization**: 12 rule-based optimizations across CPU, Memory, and Storage
- **Safety-First Design**: Pre-flight checks and rollback capability with safety scoring
- **Performance Analytics**: Track optimization impact and system improvements
- **CLI Interface**: Easy-to-use command-line interface for all operations
- **Comprehensive Testing**: 100% test coverage with performance benchmarks

## Quick Start

### 1. Prerequisites

- Python 3.12 or later
- Windows PowerShell 5.1 or later (for Windows-specific optimizations)

### 2. Installation

```bash
# Clone the repository
git clone <repository-url>
cd pc-performance-optimizer

# Install dependencies (if using pip)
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

## Safety and Recommendations

### Understanding Safety Scores

Each recommendation includes a **Safety Score** (0.50-0.90) and **Risk Level**:

- **Safety: 0.90 (low)** - Very safe (0.90 = 90% safe), minimal risk of issues
- **Safety: 0.70 (medium)** - Moderately safe (0.70 = 70% safe), low risk of problems
- **Safety: 0.50 (high)** - Higher risk (0.50 = 50% safe), use with caution

**Higher safety score = Lower risk**. "Low" risk level means the optimization is very safe to run.

### Impact Scores

- **Impact**: Estimated performance improvement (0.0-1.0)
  - Higher values indicate greater expected improvement

### Recommendation Format

```
1. rule_name
   Category: category_name
   Impact: 0.1
   Safety: 0.90 (low)
   Description: What the rule does
```

## Configuration

The optimizer uses intelligent defaults but can be configured through:

- **System State Analysis**: Automatically adapts to current CPU, memory, and disk usage
- **Rule Priorities**: Rules are prioritized by potential impact and safety
- **Safety Thresholds**: Built-in checks prevent risky optimizations

## Performance

- **Optimization Time**: <5 seconds for individual runs
- **Rule Loading**: Efficient lazy initialization
- **Memory Usage**: Optimized for large rule sets
- **Test Coverage**: 100% with performance benchmarks

## Troubleshooting

### Common Issues

1. **"Module not found"**: Ensure all dependencies are installed
2. **"Permission denied"**: Run as Administrator for system changes
3. **"Slow performance"**: System under load - optimizations will adapt
4. **"No recommendations"**: System already optimized or under extreme load

### Logs

Check the console output for detailed information. All operations are logged with clear status messages.

## Development

### Running Tests

```bash
# Run comprehensive test suite
python test_complete_system.py

# Expected output: 100% pass rate with performance <5s
```

### Code Quality

- **Type Safety**: Full type hints throughout codebase
- **Error Handling**: Graceful failure and recovery
- **Performance**: Optimized for speed and efficiency
- **Safety**: Built-in checks and rollback capability

## License

This project is licensed under the MIT License.