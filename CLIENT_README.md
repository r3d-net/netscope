# NetScope Client - System Metrics Collector

This client script allows you to collect system metrics from any device and send them to your NetScope monitoring system.

## Features

- **Real-time System Monitoring**: Collects CPU, memory, disk, and network metrics
- **Cross-platform**: Works on Windows, Linux, and macOS
- **Automatic Hostname Detection**: Automatically detects the device hostname and IP address
- **Configurable**: Customizable collection intervals and server URLs
- **Logging**: Comprehensive logging to both console and file
- **Error Handling**: Robust error handling and automatic retries

## Requirements

- Python 3.6 or higher
- `psutil` library (for system metrics collection)
- `requests` library (for HTTP communication)

## Quick Start

### Windows

1. **Download the files** to the target machine:
   - `netscope_client.py`
   - `client_requirements.txt`
   - `run_netscope_client.bat`

2. **Edit the batch file** (`run_netscope_client.bat`) and update the server URL:
   ```batch
   set NETSCOPE_SERVER=http://192.168.11.115:5000
   ```

3. **Run the client**:
   ```batch
   run_netscope_client.bat
   ```

### Linux/macOS

1. **Download the files** to the target machine:
   - `netscope_client.py`
   - `client_requirements.txt`
   - `run_netscope_client.sh`

2. **Edit the shell script** (`run_netscope_client.sh`) and update the server URL:
   ```bash
   NETSCOPE_SERVER="http://192.168.11.115:5000"
   ```

3. **Make the script executable and run**:
   ```bash
   chmod +x run_netscope_client.sh
   ./run_netscope_client.sh
   ```

## Manual Installation

If you prefer to install manually:

1. **Install Python dependencies**:
   ```bash
   pip install -r client_requirements.txt
   ```

2. **Run the client**:
   ```bash
   python netscope_client.py --server http://192.168.11.115:5000 --interval 30
   ```

## Command Line Options

```bash
python netscope_client.py [OPTIONS]

Options:
  --server URL           NetScope server URL (required)
  --hostname NAME        Custom hostname (default: auto-detected)
  --interval SECONDS     Collection interval in seconds (default: 30)
  --version             Show version and exit
  --help                Show help message
```

## Examples

### Basic Usage
```bash
python netscope_client.py --server http://192.168.11.115:5000
```

### Custom Hostname and Interval
```bash
python netscope_client.py --server http://192.168.11.115:5000 --hostname "WebServer01" --interval 60
```

### Different Server
```bash
python netscope_client.py --server http://10.0.0.100:5000 --interval 45
```

## Configuration

### Server URL
Update the server URL in the script files to point to your NetScope server:
- **Windows**: Edit `run_netscope_client.bat`
- **Linux/macOS**: Edit `run_netscope_client.sh`

### Collection Interval
The default collection interval is 30 seconds. You can change this:
- **Windows**: Edit `COLLECTION_INTERVAL=30` in the batch file
- **Linux/macOS**: Edit `COLLECTION_INTERVAL=30` in the shell script
- **Command line**: Use `--interval 60` for 60 seconds

### Custom Hostname
By default, the client auto-detects the hostname. You can set a custom one:
- **Windows**: Edit `CUSTOM_HOSTNAME=MyServer` in the batch file
- **Linux/macOS**: Edit `CUSTOM_HOSTNAME="MyServer"` in the shell script
- **Command line**: Use `--hostname "MyServer"`

## Monitoring

### Logs
The client creates a log file `netscope_client.log` in the same directory with detailed information about:
- Connection status
- Metrics collection
- Errors and warnings
- Performance data

### Console Output
The client also displays real-time information in the console:
- Collection status
- Success/failure messages
- Current metrics being sent

## Troubleshooting

### Connection Issues
- **Check server URL**: Ensure the server URL is correct and accessible
- **Network connectivity**: Verify the target machine can reach the NetScope server
- **Firewall**: Check if any firewall is blocking the connection

### Permission Issues
- **Windows**: Run as Administrator if needed
- **Linux/macOS**: Ensure the script has execute permissions (`chmod +x`)

### Python Issues
- **Python not found**: Install Python 3.6+ from python.org
- **Missing packages**: Run `pip install -r client_requirements.txt`

### Performance Issues
- **High CPU usage**: Increase the collection interval
- **Memory usage**: The client uses minimal memory (~10-20MB)

## Security Considerations

- **Network security**: Use HTTPS if available
- **Firewall rules**: Only allow connections to the NetScope server
- **User permissions**: Run with minimal required permissions
- **Log files**: Consider log rotation for long-running instances

## Integration with NetScope

Once the client is running, the metrics will appear in your NetScope web interface:

1. **Network Devices**: The device will appear in the network devices list
2. **Network Metrics**: Click on the device to see its metrics
3. **System Metrics**: View detailed performance data
4. **Port Scanning**: Perform port scans on the device

## Stopping the Client

- **Windows**: Press `Ctrl+C` in the console window
- **Linux/macOS**: Press `Ctrl+C` in the terminal
- **Background**: Use `nohup` or systemd for background operation

## Support

For issues or questions:
1. Check the log file `netscope_client.log`
2. Verify network connectivity to the server
3. Ensure all dependencies are installed
4. Check the NetScope server is running and accessible
