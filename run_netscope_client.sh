#!/bin/bash

echo "NetScope Client - System Metrics Collector"
echo "==========================================="
echo

# Set your NetScope server URL here
NETSCOPE_SERVER="http://192.168.11.115:5000"

# Set collection interval (in seconds)
COLLECTION_INTERVAL=30

# Optional: Set custom hostname (leave empty for auto-detection)
CUSTOM_HOSTNAME=""

echo "Configuration:"
echo "Server URL: $NETSCOPE_SERVER"
echo "Collection Interval: $COLLECTION_INTERVAL seconds"
if [ ! -z "$CUSTOM_HOSTNAME" ]; then
    echo "Custom Hostname: $CUSTOM_HOSTNAME"
fi
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3 using your package manager"
    exit 1
fi

# Check if required packages are installed
echo "Checking dependencies..."
if ! python3 -c "import psutil, requests" &> /dev/null; then
    echo "Installing required packages..."
    pip3 install -r client_requirements.txt
    if [ $? -ne 0 ]; then
        echo "Error: Failed to install required packages"
        exit 1
    fi
fi

echo "Starting NetScope Client..."
echo "Press Ctrl+C to stop"
echo

# Build command
CMD="python3 netscope_client.py --server $NETSCOPE_SERVER --interval $COLLECTION_INTERVAL"
if [ ! -z "$CUSTOM_HOSTNAME" ]; then
    CMD="$CMD --hostname \"$CUSTOM_HOSTNAME\""
fi

# Run the client
eval $CMD
