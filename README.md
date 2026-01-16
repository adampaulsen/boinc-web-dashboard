# BOINC Web Dashboard

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

A comprehensive web-based monitoring and management dashboard for BOINC (Berkeley Open Infrastructure for Network Computing) clients.

## Features

- **Real-time Monitoring**: Live dashboard with WebSocket updates showing BOINC tasks, projects, and hardware metrics
- **Mobile-Responsive Design**: Works seamlessly on desktop, tablet, and mobile devices
- **Advanced Analytics**: Historical data tracking, trend analysis, and efficiency metrics
- **Task Management**: Filter, search, and bulk operations for BOINC tasks
- **Alert System**: Configurable alerts for temperature thresholds, RAC floors, and system health
- **Backup & Restore**: Complete backup and restore functionality for BOINC configuration
- **Service Management**: Control BOINC-related services directly from the web interface
- **API Documentation**: Interactive OpenAPI/Swagger documentation
- **Performance Optimized**: Caching layer reduces BOINC command calls by 80-90%
- **Secure**: HTTP Basic Authentication, rate limiting, and input validation

## Quick Start

### Prerequisites

- Python 3.8 or higher
- BOINC client installed and running
- System dependencies: `boinccmd`, `sensors` (for CPU temp), `rocm-smi` or `nvidia-smi` (for GPU)

### Installation

#### Option 1: Install from PyPI (when available)

```bash
pip install boinc-web-dashboard
```

#### Option 2: Install from Source

```bash
# Clone the repository
git clone https://github.com/yourusername/boinc-web-dashboard.git
cd boinc-web-dashboard

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

#### Option 3: Manual Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/boinc-web-dashboard.git
cd boinc-web-dashboard

# Install dependencies
pip install -r requirements.txt

# Run directly
python -m boinc_monitor
```

### Configuration

1. Create configuration file at `/etc/boinc-monitor.conf`:

```ini
ADMIN_USER=admin
ADMIN_PASS=your_secure_password_here
GPU_TEMP_THRESHOLD=75.0
CPU_TEMP_THRESHOLD=80.0
RAC_FLOOR=500.0
DISCORD_WEBHOOK=https://discord.com/api/webhooks/...
KWH_PRICE=0.12
```

2. See `examples/boinc-monitor.conf.example` for all available options.

### Running

#### Command Line

```bash
# Using the installed command
boinc-web

# Or using Python module
python -m boinc_monitor

# With custom host/port
python -m boinc_monitor --host 127.0.0.1 --port 8080

# Debug mode
python -m boinc_monitor --debug
```

#### Systemd Service

1. Copy the example service file:
```bash
sudo cp examples/boinc-web.service /etc/systemd/system/
```

2. Edit the service file to match your installation:
```bash
sudo nano /etc/systemd/system/boinc-web.service
```

3. Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable boinc-web.service
sudo systemctl start boinc-web.service
```

### Access the Dashboard

Open your browser and navigate to:
- Dashboard: `http://localhost:5000`
- Admin Panel: `http://localhost:5000/admin`
- Statistics: `http://localhost:5000/statistics`
- API Docs: `http://localhost:5000/api/docs`

## Configuration

### Environment Variables

The following environment variables can be used to customize paths:

- `BOINC_DATA_DIR`: BOINC data directory (default: `/var/lib/boinc`)
- `BOINC_CONFIG_DIR`: Configuration directory (default: `/etc`)
- `BOINC_MONITOR_CONFIG`: Path to config file (default: `/etc/boinc-monitor.conf`)

Example:
```bash
export BOINC_DATA_DIR=/home/user/boinc-data
export BOINC_CONFIG_DIR=/home/user/config
python -m boinc_monitor
```

### Configuration File

The configuration file (`/etc/boinc-monitor.conf`) supports the following options:

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `ADMIN_USER` | Yes | - | Web dashboard username |
| `ADMIN_PASS` | Yes | - | Web dashboard password (must not be 'CHANGE_ME') |
| `GPU_TEMP_THRESHOLD` | No | - | GPU temperature alert threshold (0-150) |
| `CPU_TEMP_THRESHOLD` | No | - | CPU temperature alert threshold (0-150) |
| `RAC_FLOOR` | No | - | Minimum RAC threshold for alerts |
| `DISCORD_WEBHOOK` | No | - | Discord webhook URL for alerts |
| `KWH_PRICE` | No | - | Electricity price per kWh (0-10) |

## API Documentation

Interactive API documentation is available at `/api/docs` when the dashboard is running.

### Key Endpoints

- `GET /api/v1/data` - Current BOINC and hardware metrics
- `GET /api/v1/history` - Historical data for charts
- `GET /api/v1/statistics` - Advanced statistics and trends
- `GET /api/v1/tasks` - Get all tasks (with filtering)
- `POST /api/v1/control` - BOINC control operations
- `POST /api/v1/save_settings` - Save BOINC settings
- `GET /health` - Health check endpoint

All API endpoints (except `/health`) require HTTP Basic Authentication.

See the [full API documentation](docs/DEVELOPER_CONTEXT.md#6-api-reference) for complete details.

## Development

### Setting Up Development Environment

```bash
# Clone the repository
git clone https://github.com/yourusername/boinc-web-dashboard.git
cd boinc-web-dashboard

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies including dev tools
pip install -r requirements.txt
pip install -e ".[dev]"

# Run tests
pytest tests/ -v
```

### Project Structure

```
boinc-web-dashboard/
├── boinc_monitor/          # Main package
│   ├── __init__.py        # Flask app factory
│   ├── __main__.py        # Entry point
│   ├── routes.py          # Route registration
│   ├── websocket.py       # WebSocket handlers
│   ├── api/              # API endpoint modules
│   ├── utils/            # Utility modules
│   ├── templates/        # HTML templates
│   └── static/           # CSS/JS assets
├── tests/                # Test suite
├── migrations/           # Database migrations
├── examples/            # Example files
└── docs/                 # Documentation
```

See [DEVELOPER_CONTEXT.md](docs/DEVELOPER_CONTEXT.md) for detailed development documentation.

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- BOINC project: https://boinc.berkeley.edu/
- Built with Flask, Flask-SocketIO, and other amazing open-source tools

## Support

- **Issues**: https://github.com/yourusername/boinc-web-dashboard/issues
- **Documentation**: See `docs/DEVELOPER_CONTEXT.md` for detailed documentation

## Changelog

### Version 1.0.0

- Initial release
- Modular architecture with 37 Python modules
- Real-time WebSocket updates
- Advanced statistics and analytics
- Task management with filtering and bulk operations
- Alert system with Discord integration
- Backup and restore functionality
- API versioning and documentation
- Performance optimizations (caching, database indexes)
