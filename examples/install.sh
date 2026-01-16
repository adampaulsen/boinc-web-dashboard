#!/bin/bash
# BOINC Web Dashboard Installation Script
# This is an optional helper script for manual installation

set -e

echo "BOINC Web Dashboard Installation Script"
echo "========================================"

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run as root (use sudo)"
    exit 1
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

# Create config directory if it doesn't exist
if [ ! -d "/etc" ]; then
    mkdir -p /etc
fi

# Copy example config if it doesn't exist
if [ ! -f "/etc/boinc-monitor.conf" ]; then
    echo "Creating configuration file..."
    cp examples/boinc-monitor.conf.example /etc/boinc-monitor.conf
    echo "Please edit /etc/boinc-monitor.conf and set ADMIN_USER and ADMIN_PASS"
else
    echo "Configuration file already exists at /etc/boinc-monitor.conf"
fi

# Install as package (optional)
read -p "Install as Python package? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    pip3 install -e .
    echo "Package installed. You can now use 'boinc-web' command."
fi

# Install systemd service (optional)
read -p "Install systemd service? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    cp examples/boinc-web.service /etc/systemd/system/boinc-web.service
    # Edit the service file to match your installation
    echo "Service file copied. Please edit /etc/systemd/system/boinc-web.service"
    echo "Then run:"
    echo "  sudo systemctl daemon-reload"
    echo "  sudo systemctl enable boinc-web.service"
    echo "  sudo systemctl start boinc-web.service"
fi

echo ""
echo "Installation complete!"
echo "Next steps:"
echo "1. Edit /etc/boinc-monitor.conf"
echo "2. Start the service: python -m boinc_monitor"
echo "   Or: boinc-web (if installed as package)"
echo "   Or: systemctl start boinc-web.service (if using systemd)"
