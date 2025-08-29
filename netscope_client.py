#!/usr/bin/env python3
"""
NetScope Client - System Metrics Collector
This script can be run on any device to collect system metrics and send them to NetScope.

Usage:
    python netscope_client.py --server http://192.168.11.115:5000 --interval 30
    python netscope_client.py --server http://192.168.11.115:5000 --interval 60 --hostname "MyServer"
"""

import argparse
import json
import logging
import os
import platform
import socket
import sys
import time
from datetime import datetime
from typing import Dict, Any

try:
    import psutil
except ImportError:
    print("Error: psutil is required. Install it with: pip install psutil")
    sys.exit(1)

try:
    import requests
except ImportError:
    print("Error: requests is required. Install it with: pip install requests")
    sys.exit(1)


class NetScopeClient:
    def __init__(self, server_url: str, hostname: str = None, interval: int = 30):
        self.server_url = server_url.rstrip('/')
        self.hostname = hostname or self._get_hostname()
        self.interval = interval
        self.session = requests.Session()
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('netscope_client.log')
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        self.logger.info(f"NetScope Client initialized")
        self.logger.info(f"Server URL: {self.server_url}")
        self.logger.info(f"Hostname: {self.hostname}")
        self.logger.info(f"Collection interval: {self.interval} seconds")
    
    def _get_hostname(self) -> str:
        """Get the hostname of the current machine"""
        try:
            return socket.gethostname()
        except:
            return platform.node()
    
    def _get_local_ip_address(self) -> str:
        """Get the local IP address of the current machine"""
        try:
            # Create a socket to get local IP
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                # Doesn't actually connect, just gets local IP
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except Exception:
            # Fallback: try to get IP from network interfaces
            try:
                for interface, addrs in psutil.net_if_addrs().items():
                    for addr in addrs:
                        if addr.family == socket.AF_INET and not addr.address.startswith('127.'):
                            return addr.address
            except:
                pass
            return "Unknown"
    
    def collect_system_metrics(self) -> Dict[str, Any]:
        """Collect system metrics using psutil"""
        try:
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            cpu_frequency_mhz = cpu_freq.current if cpu_freq else None
            
            # Memory metrics
            memory = psutil.virtual_memory()
            memory_total_gb = memory.total / (1024**3)
            memory_available_gb = memory.available / (1024**3)
            memory_used_gb = memory.used / (1024**3)
            memory_usage_percent = memory.percent
            
            # Disk metrics
            disk = psutil.disk_usage('/')
            disk_total_gb = disk.total / (1024**3)
            disk_used_gb = disk.used / (1024**3)
            disk_free_gb = disk.free / (1024**3)
            disk_usage_percent = (disk.used / disk.total) * 100
            
            # Network metrics
            network = psutil.net_io_counters()
            network_bytes_sent = network.bytes_sent
            network_bytes_recv = network.bytes_recv
            network_packets_sent = network.packets_sent
            network_packets_recv = network.packets_recv
            
            # System boot time
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            
            # Get local IP address
            ip_address = self._get_local_ip_address()
            
            metrics = {
                "timestamp": datetime.utcnow().isoformat(),
                "cpu": {
                    "usage_percent": cpu_percent,
                    "count": cpu_count,
                    "frequency_mhz": cpu_frequency_mhz
                },
                "memory": {
                    "total_gb": round(memory_total_gb, 2),
                    "available_gb": round(memory_available_gb, 2),
                    "used_gb": round(memory_used_gb, 2),
                    "usage_percent": round(memory_usage_percent, 1)
                },
                "disk": {
                    "total_gb": round(disk_total_gb, 2),
                    "used_gb": round(disk_used_gb, 2),
                    "free_gb": round(disk_free_gb, 2),
                    "usage_percent": round(disk_usage_percent, 2)
                },
                "network": {
                    "bytes_sent": network_bytes_sent,
                    "bytes_recv": network_bytes_recv,
                    "packets_sent": network_packets_sent,
                    "packets_recv": network_packets_recv
                },
                "system": {
                    "boot_time": boot_time.isoformat(),
                    "hostname": self.hostname,
                    "ip_address": ip_address
                }
            }
            
            self.logger.info(f"Collected metrics for {self.hostname} ({ip_address})")
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error collecting system metrics: {e}")
            return None
    
    def send_metrics(self, metrics: Dict[str, Any]) -> bool:
        """Send metrics to the NetScope server"""
        try:
            url = f"{self.server_url}/api/metrics"
            headers = {
                'Content-Type': 'application/json',
                'User-Agent': f'NetScope-Client/{self.hostname}'
            }
            
            response = self.session.post(url, json=metrics, headers=headers, timeout=10)
            
            if response.status_code == 200:
                self.logger.info(f"Successfully sent metrics to {self.server_url}")
                return True
            else:
                self.logger.error(f"Failed to send metrics. Status: {response.status_code}, Response: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Network error sending metrics: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error sending metrics: {e}")
            return False
    
    def run(self):
        """Main collection loop"""
        self.logger.info("Starting NetScope Client...")
        self.logger.info("Press Ctrl+C to stop")
        
        try:
            while True:
                # Collect metrics
                metrics = self.collect_system_metrics()
                
                if metrics:
                    # Send metrics
                    success = self.send_metrics(metrics)
                    if success:
                        self.logger.info(f"Collection cycle completed. Waiting {self.interval} seconds...")
                    else:
                        self.logger.warning("Failed to send metrics, will retry next cycle")
                else:
                    self.logger.error("Failed to collect metrics")
                
                # Wait for next collection cycle
                time.sleep(self.interval)
                
        except KeyboardInterrupt:
            self.logger.info("NetScope Client stopped by user")
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            raise


def main():
    parser = argparse.ArgumentParser(description='NetScope Client - System Metrics Collector')
    parser.add_argument('--server', required=True, 
                       help='NetScope server URL (e.g., http://192.168.11.115:5000)')
    parser.add_argument('--hostname', 
                       help='Custom hostname (default: auto-detected)')
    parser.add_argument('--interval', type=int, default=30,
                       help='Collection interval in seconds (default: 30)')
    parser.add_argument('--version', action='version', version='NetScope Client 1.0')
    
    args = parser.parse_args()
    
    # Validate server URL
    if not args.server.startswith(('http://', 'https://')):
        print("Error: Server URL must start with http:// or https://")
        sys.exit(1)
    
    # Create and run client
    client = NetScopeClient(
        server_url=args.server,
        hostname=args.hostname,
        interval=args.interval
    )
    
    client.run()


if __name__ == "__main__":
    main()
