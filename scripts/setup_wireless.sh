#!/bin/bash

# TP-Link Archer T2U Plus Driver Installation
# For Kali Linux

set -e

echo "==========================================="
echo "TP-Link Archer T2U Plus Driver Installation"
echo "==========================================="

# Check if adapter is connected
if ! lsusb | grep -q "0bda:8812\|0bda:881a\|0bda:8811"; then
    echo "⚠️  TP-Link adapter not detected!"
    echo "Please connect your adapter and try again."
    exit 1
fi

echo "✓ TP-Link adapter detected"

# Install dependencies
echo "[1/4] Installing dependencies..."
sudo apt install -y \
    dkms \
    git \
    build-essential \
    libelf-dev \
    linux-headers-$(uname -r)

# Navigate to /opt for installation
cd /opt

# Remove old driver if exists
if [ -d "rtl8812au" ]; then
    echo "Removing old driver..."
    sudo rm -rf rtl8812au
fi

# Clone driver repository
echo "[2/4] Downloading driver..."
sudo git clone https://github.com/aircrack-ng/rtl8812au.git

# Navigate to driver directory
cd rtl8812au

# Install driver
echo "[3/4] Building and installing driver..."
sudo make dkms_install

# Check if installation was successful
echo "[4/4] Verifying installation..."
if iwconfig 2>&1 | grep -q "wlan"; then
    echo ""
    echo "==========================================="
    echo "✓ Driver installed successfully!"
    echo "==========================================="
    echo ""
    iwconfig
    echo ""
    echo "To enable monitor mode:"
    echo "  sudo airmon-ng start wlan0"
    echo ""
    echo "To check packet injection:"
    echo "  sudo aireplay-ng --test wlan0"
    echo ""
else
    echo "⚠️  Installation may have issues"
    echo "Try rebooting your system: sudo reboot"
fi
