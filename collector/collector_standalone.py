#!/usr/bin/env python3
"""
Standalone NetScope Collector
Optimized for running outside Docker containers
"""

import os
import sys
import time
import json
import logging
import subprocess
import requests
import psutil
import nmap
from datetime import datetime
from typing import Dict, List, Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class StandaloneCollector:
    def __init__(self):
        self.api_url = os.environ.get('API_URL', 'http://localhost:5000/api')
        self.collection_interval = int(os.environ.get('COLLECTION_INTERVAL', '30'))
        self.nm = nmap.PortScanner()
        
        logger.info(f"Initialized collector with API URL: {self.api_url}")
        logger.info(f"Collection interval: {self.collection_interval} seconds")
    
    def get_system_metrics(self, target_ip: str = None) -> Dict[str, Any]:
        """Collect system metrics from the local system"""
        try:
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            # Memory metrics
            memory = psutil.virtual_memory()
            
            # Disk metrics
            disk = psutil.disk_usage('/')
            
            # Network metrics
            network = psutil.net_io_counters()
            
            # System info
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            hostname = self._get_hostname()
            ip_address = self._get_local_ip_address()
            
            metrics = {
                "timestamp": datetime.now().isoformat(),
                "cpu": {
                    "usage_percent": cpu_percent,
                    "count": cpu_count,
                    "frequency_mhz": cpu_freq.current if cpu_freq else None
                },
                "memory": {
                    "total_gb": round(memory.total / (1024**3), 2),
                    "available_gb": round(memory.available / (1024**3), 2),
                    "used_gb": round(memory.used / (1024**3), 2),
                    "usage_percent": round(memory.percent, 2)
                },
                "disk": {
                    "total_gb": round(disk.total / (1024**3), 2),
                    "used_gb": round(disk.used / (1024**3), 2),
                    "free_gb": round(disk.free / (1024**3), 2),
                    "usage_percent": round((disk.used / disk.total) * 100, 2)
                },
                "network": {
                    "bytes_sent": network.bytes_sent,
                    "bytes_recv": network.bytes_recv,
                    "packets_sent": network.packets_sent,
                    "packets_recv": network.packets_recv
                },
                "system": {
                    "boot_time": boot_time.isoformat(),
                    "hostname": hostname,
                    "ip_address": ip_address
                }
            }
            
            logger.info(f"Collected system metrics for {hostname} ({ip_address})")
            return metrics
            
        except Exception as e:
            logger.error(f"Error collecting system metrics: {e}")
            return {}
    
    def _get_hostname(self) -> str:
        """Get the hostname of the system"""
        try:
            return os.uname().nodename if hasattr(os, 'uname') else os.environ.get('COMPUTERNAME', 'Unknown')
        except:
            return 'Unknown'
    
    def _get_local_ip_address(self) -> str:
        """Get the local IP address"""
        try:
            import socket
            
            # First pass: look for non-virtual, non-link-local interfaces
            for interface, addrs in psutil.net_if_addrs().items():
                for addr in addrs:
                    if addr.family == socket.AF_INET and not addr.address.startswith('127.'):
                        # Skip link-local addresses (169.254.x.x)
                        if addr.address.startswith('169.254.'):
                            continue
                        # Skip virtual interfaces
                        if any(virtual in interface.lower() for virtual in ['vpn', 'virtual', 'docker', 'vmware', 'hyper-v', 'vethernet']):
                            continue
                        return addr.address
            
            # Second pass: look for any non-loopback, non-link-local address
            for interface, addrs in psutil.net_if_addrs().items():
                for addr in addrs:
                    if addr.family == socket.AF_INET and not addr.address.startswith('127.'):
                        if not addr.address.startswith('169.254.'):
                            return addr.address
            
            return 'Unknown'
        except:
            return 'Unknown'
    
    def scan_network(self) -> List[Dict[str, Any]]:
        """Scan the network for devices"""
        try:
            # Check if custom network range is specified
            custom_network = os.environ.get('NETWORK_RANGE')
            if custom_network:
                network_range = custom_network
                logger.info(f"Using custom network range: {network_range}")
            else:
                # Get local network
                local_ip = self._get_local_ip_address()
                if local_ip == 'Unknown':
                    logger.error("Could not determine local IP address")
                    return []
                
                # Determine network range (assuming /24)
                network_parts = local_ip.split('.')
                network_range = f"{network_parts[0]}.{network_parts[1]}.{network_parts[2]}.0/24"
                logger.info(f"Using detected network range: {network_range}")
            
            # Use nmap for network discovery
            scan_args = '-sn -PR -PE -PP -PM -T4 --max-retries 2'
            self.nm.scan(hosts=network_range, arguments=scan_args)
            
            devices = []
            for host in self.nm.all_hosts():
                if self.nm[host].state() == 'up':
                    # Skip broadcast and network addresses
                    if host.endswith('.0') or host.endswith('.255'):
                        continue
                    
                    # Get MAC address
                    mac_address = 'Unknown'
                    if 'addresses' in self.nm[host] and 'mac' in self.nm[host]['addresses']:
                        mac_address = self.nm[host]['addresses']['mac']
                    
                    # Get hostname
                    hostname = self._get_device_hostname(host, mac_address)
                    
                    device = {
                        "ip_address": host,
                        "mac_address": mac_address,
                        "hostname": hostname,
                        "status": "online",
                        "last_seen": datetime.now().isoformat()
                    }
                    devices.append(device)
            
            logger.info(f"Found {len(devices)} devices on network {network_range}")
            return devices
            
        except Exception as e:
            logger.error(f"Error scanning network: {e}")
            return []
    
    def _get_device_hostname(self, ip: str, mac: str) -> str:
        """Get a meaningful hostname for a device"""
        try:
            # Try to get actual hostname
            if self.nm[ip].hostname():
                return self.nm[ip].hostname()
            
            # Assign generic names based on IP patterns
            ip_parts = ip.split('.')
            last_octet = int(ip_parts[3])
            
            if last_octet == 1:
                return "Router/Gateway"
            elif last_octet == 255:
                return "Broadcast Address"
            elif ip == self._get_local_ip_address():
                return "Localhost Device"
            else:
                return f"Device {last_octet}"
                
        except:
            return "Unknown"
    
    def scan_ports(self, ip_address: str) -> List[Dict[str, Any]]:
        """Scan ports on a specific IP address"""
        try:
            logger.info(f"Scanning ports on {ip_address}")
            
            # Use TCP connect scan (doesn't require root privileges)
            scan_args = '-sT -sV --version-intensity 5 -T4'
            self.nm.scan(hosts=ip_address, arguments=scan_args)
            
            results = []
            if ip_address in self.nm.all_hosts():
                for proto in self.nm[ip_address].all_protocols():
                    ports = self.nm[ip_address][proto].keys()
                    for port in ports:
                        port_info = self.nm[ip_address][proto][port]
                        result = {
                            "ip_address": ip_address,
                            "timestamp": datetime.now().isoformat(),
                            "port": port,
                            "protocol": proto,
                            "state": port_info.get('state', ''),
                            "service": port_info.get('name', ''),
                            "version": port_info.get('version', ''),
                            "banner": port_info.get('product', '')
                        }
                        results.append(result)
            
            logger.info(f"Found {len(results)} open ports on {ip_address}")
            return results
            
        except Exception as e:
            logger.error(f"Error scanning ports on {ip_address}: {e}")
            return []
    
    def send_metrics(self, metrics: Dict[str, Any]) -> bool:
        """Send metrics to the backend API"""
        try:
            response = requests.post(
                f"{self.api_url}/metrics",
                json=metrics,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            response.raise_for_status()
            logger.info("Successfully sent system metrics")
            return True
        except Exception as e:
            logger.error(f"Error sending metrics: {e}")
            return False
    
    def send_network_devices(self, devices: List[Dict[str, Any]]) -> bool:
        """Send network devices to the backend API"""
        try:
            response = requests.post(
                f"{self.api_url}/network/devices",
                json=devices,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            response.raise_for_status()
            logger.info(f"Successfully sent {len(devices)} network devices")
            return True
        except Exception as e:
            logger.error(f"Error sending network devices: {e}")
            return False
    
    def send_port_scan_results(self, results: List[Dict[str, Any]]) -> bool:
        """Send port scan results to the backend API"""
        try:
            response = requests.post(
                f"{self.api_url}/network/port-scan-results",
                json=results,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            response.raise_for_status()
            logger.info(f"Successfully sent {len(results)} port scan results")
            return True
        except Exception as e:
            logger.error(f"Error sending port scan results: {e}")
            return False
    
    def check_pending_port_scans(self) -> List[str]:
        """Check for pending port scan requests"""
        try:
            response = requests.get(
                f"{self.api_url}/network/pending-port-scans",
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            logger.debug(f"Raw pending scans response: {data}")
            
            # Handle both list format and object format
            if isinstance(data, list):
                pending_scans = data
            elif isinstance(data, dict) and 'pendingScans' in data:
                pending_scans = data['pendingScans']
            else:
                pending_scans = []
            
            logger.debug(f"Parsed pending scans: {pending_scans}")
            
            if pending_scans:
                logger.info(f"Found {len(pending_scans)} pending port scan requests: {pending_scans}")
            return pending_scans if isinstance(pending_scans, list) else []
        except Exception as e:
            logger.debug(f"Error checking pending port scans: {e}")
            return []
    
    def collect_and_send(self):
        """Main collection loop"""
        logger.info("Starting collection loop")
        
        while True:
            try:
                # Collect and send system metrics
                metrics = self.get_system_metrics()
                if metrics:
                    self.send_metrics(metrics)
                
                # Scan network and send devices
                devices = self.scan_network()
                if devices:
                    self.send_network_devices(devices)
                
                # Check for pending port scans
                pending_scans = self.check_pending_port_scans()
                for ip_address in pending_scans:
                    port_results = self.scan_ports(ip_address)
                    if port_results:
                        self.send_port_scan_results(port_results)
                
                logger.info(f"Collection cycle completed. Waiting {self.collection_interval} seconds...")
                time.sleep(self.collection_interval)
                
            except KeyboardInterrupt:
                logger.info("Collection stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in collection loop: {e}")
                time.sleep(10)  # Wait before retrying

if __name__ == "__main__":
    collector = StandaloneCollector()
    collector.collect_and_send()
