#!/bin/bash

# Honeypot Platform Setup Script
# For Kali Linux

set -e

echo "========================================="
echo "Honeypot Platform Setup"
echo "========================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
   echo "Please run as root (sudo ./setup.sh)"
   exit 1
fi

echo "[1/7] Updating system..."
apt update
apt upgrade -y

echo "[2/7] Installing system dependencies..."
apt install -y \
    python3-pip \
    python3-venv \
    python3-dev \
    git \
    libssl-dev \
    libffi-dev \
    build-essential \
    libpython3-dev \
    authbind \
    sqlite3 \
    aircrack-ng

echo "[3/7] Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "[4/7] Setting up Cowrie honeypot..."
cd scripts
chmod +x install_cowrie.sh
./install_cowrie.sh
cd ..

echo "[5/7] Checking for TP-Link T2U Plus adapter..."
if lsusb | grep -q "0bda:8812\|0bda:881a\|0bda:8811"; then
    echo "TP-Link adapter detected! Installing driver..."
    cd scripts
    chmod +x setup_wireless.sh
    ./setup_wireless.sh
    cd ..
else
    echo "TP-Link adapter not detected. Skipping wireless setup."
    echo "You can run scripts/setup_wireless.sh later if needed."
fi

echo "[6/7] Initializing database..."
python3 run.py --init-db

echo "[7/7] Setting up log directory..."
mkdir -p logs
chmod 755 logs

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "To start the platform:"
echo "  1. source venv/bin/activate"
echo "  2. sudo python3 run.py"
echo ""
echo "Dashboard: http://localhost:5000"
echo "Default credentials:"
echo "  Username: admin"
echo "  Password: HoneyP0t@2024"
echo ""
echo "⚠️  IMPORTANT: Change the default password immediately!"
echo "========================================="
