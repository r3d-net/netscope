@echo off
echo Starting NetScope Collector (Standalone Mode)
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Check if required packages are installed
echo Checking dependencies...
python -c "import psutil, requests, nmap" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install -r collector/requirements.txt
    if errorlevel 1 (
        echo Error: Failed to install required packages
        pause
        exit /b 1
    )
)

REM Check if nmap is installed
nmap --version >nul 2>&1
if errorlevel 1 (
    echo Warning: nmap is not installed or not in PATH
    echo Network scanning features may not work properly
    echo Please install nmap from https://nmap.org/
    echo.
)

echo Starting collector...
echo Press Ctrl+C to stop
echo.

REM Set environment variables
set API_URL=http://localhost:5000/api
set COLLECTION_INTERVAL=30
set NETWORK_RANGE=192.168.11.0/24

echo Network Range: %NETWORK_RANGE%
echo API URL: %API_URL%
echo Collection Interval: %COLLECTION_INTERVAL% seconds
echo.

REM Run the collector
python run_collector.py

pause
