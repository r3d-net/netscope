@echo off
echo NetScope Client - System Metrics Collector
echo ===========================================
echo.

REM Set your NetScope server URL here
set NETSCOPE_SERVER=http://192.168.11.115:5000

REM Set collection interval (in seconds)
set COLLECTION_INTERVAL=30

REM Optional: Set custom hostname (leave empty for auto-detection)
set CUSTOM_HOSTNAME=

echo Configuration:
echo Server URL: %NETSCOPE_SERVER%
echo Collection Interval: %COLLECTION_INTERVAL% seconds
if not "%CUSTOM_HOSTNAME%"=="" echo Custom Hostname: %CUSTOM_HOSTNAME%
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if required packages are installed
echo Checking dependencies...
python -c "import psutil, requests" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install -r client_requirements.txt
    if errorlevel 1 (
        echo Error: Failed to install required packages
        pause
        exit /b 1
    )
)

echo Starting NetScope Client...
echo Press Ctrl+C to stop
echo.

REM Build command
set CMD=python netscope_client.py --server %NETSCOPE_SERVER% --interval %COLLECTION_INTERVAL%
if not "%CUSTOM_HOSTNAME%"=="" set CMD=%CMD% --hostname "%CUSTOM_HOSTNAME%"

REM Run the client
%CMD%

pause
