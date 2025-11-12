#!/bin/bash

# Cowrie Honeypot Installation Script
# For Kali Linux

set -e

echo "Installing Cowrie SSH/Telnet Honeypot..."

# Check if cowrie user exists
if id "cowrie" &>/dev/null; then
    echo "Cowrie user already exists"
else
    echo "Creating cowrie user..."
    sudo adduser --disabled-password --gecos "" cowrie
fi

# Install dependencies
echo "Installing dependencies..."
sudo apt-get install -y \
    git \
    python3-pip \
    python3-venv \
    libssl-dev \
    libffi-dev \
    build-essential \
    libpython3-dev \
    python3-minimal \
    authbind

# Switch to cowrie user for installation
echo "Cloning Cowrie repository..."
sudo -u cowrie bash << 'EOF'
cd /home/cowrie

# Clone if doesn't exist
if [ ! -d "cowrie" ]; then
    git clone https://github.com/cowrie/cowrie.git
    cd cowrie
else
    cd cowrie
    git pull
fi

# Create virtual environment
echo "Setting up Python virtual environment..."
python3 -m venv cowrie-env

# Activate and install requirements
source cowrie-env/bin/activate
pip install --upgrade pip
pip install --upgrade -r requirements.txt

# Create configuration
if [ ! -f "etc/cowrie.cfg" ]; then
    echo "Creating configuration..."
    cp etc/cowrie.cfg.dist etc/cowrie.cfg
fi

# Create userdb
if [ ! -f "etc/userdb.txt" ]; then
    cp etc/userdb.txt.dist etc/userdb.txt
fi

echo "Cowrie installation complete!"
EOF

# Configure authbind for low ports (optional)
echo "Configuring ports..."
if [ ! -f "/etc/authbind/byport/22" ]; then
    sudo touch /etc/authbind/byport/22
    sudo chmod 777 /etc/authbind/byport/22
fi

if [ ! -f "/etc/authbind/byport/23" ]; then
    sudo touch /etc/authbind/byport/23
    sudo chmod 777 /etc/authbind/byport/23
fi

echo ""
echo "Cowrie installation completed successfully!"
echo ""
echo "To start Cowrie:"
echo "  sudo -u cowrie /home/cowrie/cowrie/bin/cowrie start"
echo ""
