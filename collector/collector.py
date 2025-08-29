#!/usr/bin/env python3
"""
System and Network Monitoring Collector
Collects system metrics and network information, sends to backend API
"""

import psutil
import requests
import schedule
import time
import json
import os
import nmap
from datetime import datetime
from typing import Dict, List, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SystemCollector:
    def __init__(self, api_url: str = "http://localhost:5000/api"):
        self.api_url = api_url
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})
        
        # Configure psutil to read from host system if running in Docker
        self._configure_psutil()
        
    def _configure_psutil(self):
        """Configure psutil to read from host system when running in Docker"""
        try:
            # Check if we're running in Docker and host paths are mounted
            if os.path.exists('/host/proc') and os.path.exists('/host/sys'):
                # Configure psutil to read from host system
                psutil.PROCFS_PATH = '/host/proc'
                psutil.SYSFS_PATH = '/host/sys'
                logger.info("Configured psutil to read from host system")
            else:
                logger.info("Using container system metrics")
        except Exception as e:
            logger.warning(f"Could not configure psutil for host system: {e}")
        
    def get_system_metrics(self, target_ip: str = None) -> Dict[str, Any]:
        """Collect system metrics from local or remote system"""
        try:
            # If target_ip is provided and different from local IP, try remote collection
            if target_ip and target_ip != self._get_local_ip_address():
                return self._get_remote_metrics(target_ip)
            
            # Local system metrics
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            
            # Memory metrics
            memory = psutil.virtual_memory()
            
            # Disk metrics - try to get root filesystem
            try:
                disk = psutil.disk_usage('/')
            except:
                # Fallback to any available filesystem
                disk = psutil.disk_usage('/app')
            
            try:
                disk_io = psutil.disk_io_counters()
            except:
                disk_io = None
            
            # Network metrics
            try:
                network_io = psutil.net_io_counters()
            except:
                network_io = None
            
            # System info
            boot_time = psutil.boot_time()
            
            metrics = {
                "timestamp": datetime.utcnow().isoformat(),
                "cpu": {
                    "usage_percent": cpu_percent,
                    "count": cpu_count,
                    "frequency_mhz": cpu_freq.current if cpu_freq else None
                },
                "memory": {
                    "total_gb": round(memory.total / (1024**3), 2),
                    "available_gb": round(memory.available / (1024**3), 2),
                    "used_gb": round(memory.used / (1024**3), 2),
                    "usage_percent": memory.percent
                },
                "disk": {
                    "total_gb": round(disk.total / (1024**3), 2),
                    "used_gb": round(disk.used / (1024**3), 2),
                    "free_gb": round(disk.free / (1024**3), 2),
                    "usage_percent": round((disk.used / disk.total) * 100, 2)
                },
                "network": {
                    "bytes_sent": network_io.bytes_sent if network_io else 0,
                    "bytes_recv": network_io.bytes_recv if network_io else 0,
                    "packets_sent": network_io.packets_sent if network_io else 0,
                    "packets_recv": network_io.packets_recv if network_io else 0
                },
                "system": {
                    "boot_time": datetime.fromtimestamp(boot_time).isoformat(),
                    "hostname": self._get_hostname(),
                    "ip_address": self._get_local_ip_address()
                }
            }
            
            logger.info(f"Collected system metrics - CPU: {cpu_percent}%, Memory: {memory.percent}%")
            return metrics
            
        except Exception as e:
            logger.error(f"Error collecting system metrics: {e}")
            # Return None instead of empty dict to indicate failure
            return None
    
    def scan_network(self) -> List[Dict[str, Any]]:
        """Scan local network for devices"""
        try:
            devices = []
            nm = nmap.PortScanner()
            
            # Focus on the main network with ping scan
            network = "192.168.100.0/24"
            
            try:
                logger.info(f"Scanning network: {network}")
                
                # Use ping scan with MAC address detection
                # -sn: Ping scan only (no port scan)
                # -PR: ARP ping (gets MAC addresses)
                # -PE: ICMP echo request
                # -PP: ICMP timestamp request
                # -PM: ICMP netmask request
                # -T4: Aggressive timing
                # --max-retries 2: Reasonable retries
                # -v: Verbose output for debugging
                # --send-eth: Send raw ethernet frames (requires root)
                nm.scan(hosts=network, arguments='-sn -PR -PE -PP -PM -T4 --max-retries 2 -v --send-eth')
                
                for host in nm.all_hosts():
                    if nm[host].state() == 'up':
                        # Try to get MAC address from nmap results
                        mac_address = 'Unknown'
                        try:
                            # Debug: Log what nmap found for this host
                            logger.debug(f"Nmap results for {host}: {nm[host]}")
                            
                            # Get MAC address from nmap scan results
                            if 'addresses' in nm[host] and 'mac' in nm[host]['addresses']:
                                mac_address = nm[host]['addresses']['mac']['addr']
                                logger.info(f"Found MAC address for {host}: {mac_address}")
                            else:
                                logger.debug(f"No MAC address found in nmap results for {host}")
                                
                                # Fallback: Try to get from container ARP table
                                try:
                                    if os.path.exists('/proc/net/arp'):
                                        with open('/proc/net/arp', 'r') as f:
                                            arp_lines = f.readlines()
                                            for line in arp_lines[1:]:  # Skip header
                                                parts = line.split()
                                                if len(parts) >= 4 and parts[0] == host:
                                                    mac = parts[3]
                                                    if mac != '00:00:00:00:00:00' and mac != '<incomplete>':
                                                        mac_address = mac
                                                        logger.info(f"Found MAC address from ARP table for {host}: {mac_address}")
                                                        break
                                except Exception as arp_e:
                                    logger.debug(f"Could not read ARP table for {host}: {arp_e}")
                                    
                        except Exception as e:
                            logger.debug(f"Could not get MAC address for {host}: {e}")
                        
                        # Try to get hostname using reverse DNS
                        hostname = 'Unknown'
                        try:
                            import socket
                            hostname = socket.gethostbyaddr(host)[0]
                            logger.debug(f"Reverse DNS lookup for {host}: {hostname}")
                        except Exception as e:
                            logger.debug(f"Reverse DNS failed for {host}: {e}")
                            # If reverse DNS fails, try to get from nmap results
                            hostnames = nm[host].get('hostnames', [])
                            if hostnames and len(hostnames) > 0:
                                hostname = hostnames[0].get('name', 'Unknown')
                                logger.debug(f"Nmap hostname for {host}: {hostname}")
                        
                        # Filter out broadcast addresses and other non-device IPs
                        if host.endswith('.255') or host.endswith('.0'):
                            logger.debug(f"Skipping broadcast/network address: {host}")
                            continue
                        
                        # If hostname is still unknown, try to identify device type
                        if hostname == 'Unknown' or hostname == '':
                            # Identify common device types based on IP patterns
                            if host.endswith('.1'):
                                hostname = 'Router/Gateway'
                            elif host.endswith('.7'):
                                hostname = 'Localhost Device'
                            else:
                                hostname = f'Device {host.split(".")[-1]}'
                            logger.debug(f"Assigned hostname for {host}: {hostname}")
                        
                        device_info = {
                            "ip_address": host,
                            "mac_address": mac_address,
                            "hostname": hostname,
                            "status": "online",
                            "last_seen": datetime.utcnow().isoformat()
                        }
                        devices.append(device_info)
                
                logger.info(f"Found {len(devices)} devices on network {network}")
                
            except Exception as e:
                logger.warning(f"Failed to scan network {network}: {e}")
            
            if not devices:
                logger.warning("No devices found on scanned network")
                
        except Exception as e:
            logger.error(f"Error scanning network: {e}")
            
        return devices
    
    def _get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            # When running in Docker, try to get the host network IP
            # First try to read from host network interface
            if os.path.exists('/host/proc/net/route'):
                import subprocess
                try:
                    # Try to get the default gateway from host
                    result = subprocess.run(['cat', '/host/proc/net/route'], 
                                          capture_output=True, text=True, timeout=5)
                    if result.returncode == 0:
                        lines = result.stdout.strip().split('\n')
                        for line in lines[1:]:  # Skip header
                            parts = line.split()
                            if len(parts) >= 2 and parts[1] == '00000000':  # Default route
                                # Convert hex IP to decimal
                                hex_ip = parts[2]
                                if len(hex_ip) == 8:
                                    ip_parts = [int(hex_ip[i:i+2], 16) for i in range(0, 8, 2)]
                                    ip_parts.reverse()  # Convert from network byte order
                                    gateway_ip = '.'.join(map(str, ip_parts))
                                    # Use the gateway IP to determine network
                                    network_parts = gateway_ip.split('.')
                                    network_parts[-1] = '0'
                                    return '.'.join(network_parts) + '/24'
                except:
                    pass
            
            # Fallback: try to get from container network
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            # If we're in Docker (172.x.x.x), try to get host network
            if local_ip.startswith('172.'):
                # Try to connect to host network via host.docker.internal
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    s.connect(("host.docker.internal", 80))
                    host_ip = s.getsockname()[0]
                    s.close()
                    if not host_ip.startswith('172.'):
                        network_parts = host_ip.split('.')
                        network_parts[-1] = '0'
                        return '.'.join(network_parts) + '/24'
                except:
                    pass
            
            # Default fallback
            network_parts = local_ip.split('.')
            network_parts[-1] = '0'
            return '.'.join(network_parts) + '/24'
        except Exception as e:
            logger.error(f"Error getting local IP: {e}")
            return None
    
    def _get_hostname(self) -> str:
        """Get the hostname of the system"""
        try:
            import socket
            return socket.gethostname()
        except Exception as e:
            logger.warning(f"Could not get hostname: {e}")
            return "Unknown"
    
    def _get_local_ip_address(self) -> str:
        """Get the local IP address of the system"""
        try:
            import socket
            # Try to get the IP address by connecting to an external address
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception as e:
            logger.warning(f"Could not get local IP address: {e}")
            return "Unknown"
    
    def _get_remote_metrics(self, target_ip: str) -> Dict[str, Any]:
        """Attempt to collect metrics from a remote device"""
        try:
            logger.info(f"Attempting to collect metrics from remote device: {target_ip}")
            
            # Try different methods to get remote metrics
            metrics = self._try_http_metrics(target_ip)
            if metrics:
                return metrics
            
            # If all methods fail, return basic connectivity info
            logger.warning(f"Could not collect detailed metrics from {target_ip}, using basic info")
            return self._get_basic_remote_info(target_ip)
            
        except Exception as e:
            logger.error(f"Error collecting remote metrics from {target_ip}: {e}")
            return None
    
    def _try_http_metrics(self, target_ip: str) -> Dict[str, Any]:
        """Try to collect metrics using HTTP/API endpoints"""
        try:
            # Try common monitoring endpoints
            endpoints = [
                f"http://{target_ip}:8080/metrics",
                f"http://{target_ip}:9100/metrics",  # Prometheus node exporter
                f"http://{target_ip}:3000/api/metrics",
                f"http://{target_ip}/metrics"
            ]
            
            for endpoint in endpoints:
                try:
                    response = requests.get(endpoint, timeout=5)
                    if response.status_code == 200:
                        logger.info(f"Found metrics endpoint: {endpoint}")
                        # Parse the response and convert to our format
                        return self._parse_http_metrics(response.text, target_ip)
                except:
                    continue
            
            return None
            
        except Exception as e:
            logger.debug(f"HTTP metrics collection failed for {target_ip}: {e}")
            return None
    
    def _parse_http_metrics(self, response_text: str, target_ip: str) -> Dict[str, Any]:
        """Parse HTTP response and convert to our metrics format"""
        try:
            # Basic parsing - this would need to be enhanced based on actual endpoints
            metrics = {
                "timestamp": datetime.utcnow().isoformat(),
                "cpu": {
                    "usage_percent": 0.0,  # Would need to parse from response
                    "count": 1,
                    "frequency_mhz": None
                },
                "memory": {
                    "total_gb": 0.0,
                    "available_gb": 0.0,
                    "used_gb": 0.0,
                    "usage_percent": 0.0
                },
                "disk": {
                    "total_gb": 0.0,
                    "used_gb": 0.0,
                    "free_gb": 0.0,
                    "usage_percent": 0.0
                },
                "network": {
                    "bytes_sent": 0,
                    "bytes_recv": 0,
                    "packets_sent": 0,
                    "packets_recv": 0
                },
                "system": {
                    "boot_time": datetime.utcnow().isoformat(),
                    "hostname": f"Device-{target_ip.split('.')[-1]}",
                    "ip_address": target_ip
                }
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error parsing HTTP metrics: {e}")
            return None
    
    def _get_basic_remote_info(self, target_ip: str) -> Dict[str, Any]:
        """Get basic information about a remote device"""
        try:
            # Try to get hostname
            hostname = self._get_remote_hostname(target_ip)
            
            metrics = {
                "timestamp": datetime.utcnow().isoformat(),
                "cpu": {
                    "usage_percent": 0.0,
                    "count": 1,
                    "frequency_mhz": None
                },
                "memory": {
                    "total_gb": 0.0,
                    "available_gb": 0.0,
                    "used_gb": 0.0,
                    "usage_percent": 0.0
                },
                "disk": {
                    "total_gb": 0.0,
                    "used_gb": 0.0,
                    "free_gb": 0.0,
                    "usage_percent": 0.0
                },
                "network": {
                    "bytes_sent": 0,
                    "bytes_recv": 0,
                    "packets_sent": 0,
                    "packets_recv": 0
                },
                "system": {
                    "boot_time": datetime.utcnow().isoformat(),
                    "hostname": hostname,
                    "ip_address": target_ip
                }
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error getting basic remote info for {target_ip}: {e}")
            return None
    
    def _get_remote_hostname(self, target_ip: str) -> str:
        """Try to get hostname for a remote IP"""
        try:
            import socket
            hostname = socket.gethostbyaddr(target_ip)[0]
            return hostname
        except:
            return f"Device-{target_ip.split('.')[-1]}"
    
    def send_metrics(self, metrics: Dict[str, Any]) -> bool:
        """Send metrics to backend API"""
        try:
            response = self.session.post(f"{self.api_url}/metrics", json=metrics)
            if response.status_code == 200:
                logger.info("Metrics sent successfully")
                return True
            else:
                logger.error(f"Failed to send metrics: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error sending metrics: {e}")
            return False
    
    def send_network_devices(self, devices: List[Dict[str, Any]]) -> bool:
        """Send network devices to backend API"""
        try:
            response = self.session.post(f"{self.api_url}/network/devices", json=devices)
            if response.status_code == 200:
                logger.info("Network devices sent successfully")
                return True
            else:
                logger.error(f"Failed to send network devices: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error sending network devices: {e}")
            return False
    
    def collect_and_send(self):
        """Main collection and sending function"""
        logger.info("Starting data collection...")
        
        # Collect local system metrics
        metrics = self.get_system_metrics()
        if metrics:
            self.send_metrics(metrics)
        
        # Check for manual scan trigger
        if self._check_manual_scan_trigger():
            logger.info("Manual network scan triggered")
            devices = self.scan_network()
            if devices:
                self.send_network_devices(devices)
                # Also collect metrics from discovered devices
                self._collect_remote_metrics(devices)
            self._clear_manual_scan_trigger()
        
        # Check for port scan triggers
        port_scan_targets = self._check_port_scan_triggers()
        for target_ip in port_scan_targets:
            logger.info(f"Port scan triggered for {target_ip}")
            port_results = self.scan_ports(target_ip)
            if port_results:
                self.send_port_scan_results(port_results)
        
        # Scan network and collect remote metrics (less frequently) - every 30 seconds
        current_time = int(time.time())
        if not hasattr(self, '_last_network_scan'):
            self._last_network_scan = 0
        
        if current_time - self._last_network_scan >= 30:
            self._last_network_scan = current_time
            devices = self.scan_network()
            if devices:
                self.send_network_devices(devices)
                # Also collect metrics from discovered devices
                self._collect_remote_metrics(devices)
    
    def _collect_remote_metrics(self, devices: List[Dict[str, Any]]):
        """Collect metrics from discovered network devices"""
        try:
            logger.info(f"Collecting metrics from {len(devices)} discovered devices")
            
            for device in devices:
                try:
                    ip_address = device.get('ip_address')
                    if ip_address and ip_address != self._get_local_ip_address():
                        logger.info(f"Collecting metrics from device: {ip_address}")
                        
                        # Collect metrics from remote device
                        remote_metrics = self.get_system_metrics(target_ip=ip_address)
                        if remote_metrics:
                            self.send_metrics(remote_metrics)
                            logger.info(f"Successfully collected metrics from {ip_address}")
                        else:
                            logger.warning(f"Failed to collect metrics from {ip_address}")
                        
                        # Small delay to avoid overwhelming the network
                        time.sleep(1)
                        
                except Exception as e:
                    logger.error(f"Error collecting metrics from device {device.get('ip_address', 'unknown')}: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error in remote metrics collection: {e}")
    
    def _check_manual_scan_trigger(self) -> bool:
        """Check if a manual scan has been triggered"""
        try:
            trigger_file = "/tmp/trigger_network_scan"
            if os.path.exists(trigger_file):
                return True
        except Exception as e:
            logger.debug(f"Error checking manual scan trigger: {e}")
        return False
    
    def _clear_manual_scan_trigger(self):
        """Clear the manual scan trigger file"""
        try:
            trigger_file = "/tmp/trigger_network_scan"
            if os.path.exists(trigger_file):
                os.remove(trigger_file)
                logger.info("Manual scan trigger cleared")
        except Exception as e:
            logger.debug(f"Error clearing manual scan trigger: {e}")
    
    def _check_port_scan_triggers(self) -> List[str]:
        """Check for port scan triggers via HTTP API and return list of IP addresses to scan"""
        try:
            response = self.session.get(f"{self.api_url}/network/pending-port-scans")
            if response.status_code == 200:
                data = response.json()
                pending_scans = data.get('pendingScans', [])
                if pending_scans:
                    logger.info(f"Found {len(pending_scans)} pending port scan requests")
                    return pending_scans
            return []
        except Exception as e:
            logger.debug(f"Error checking port scan triggers: {e}")
            return []
    
    def scan_ports(self, target_ip: str) -> List[Dict[str, Any]]:
        """Perform port scan on a specific device"""
        try:
            logger.info(f"Starting port scan for {target_ip}")
            
            nm = nmap.PortScanner()
            
            # Scan common ports
            common_ports = "21,22,23,25,53,80,110,111,135,139,143,443,993,995,1723,3306,3389,5900,8080"
            
            # Perform the port scan (using TCP connect scan instead of SYN scan to avoid root privileges)
            nm.scan(target_ip, common_ports, arguments='-sT -sV --version-intensity 5')
            
            port_results = []
            
            if target_ip in nm.all_hosts():
                for proto in nm[target_ip].all_protocols():
                    ports = nm[target_ip][proto].keys()
                    for port in ports:
                        port_info = nm[target_ip][proto][port]
                        
                        result = {
                            "ip_address": target_ip,
                            "timestamp": datetime.utcnow().isoformat(),
                            "port": port,
                            "protocol": proto,
                            "state": port_info.get('state', 'unknown'),
                            "service": port_info.get('name', ''),
                            "version": port_info.get('version', ''),
                            "banner": port_info.get('product', '') + ' ' + port_info.get('version', '')
                        }
                        
                        port_results.append(result)
                        
                        logger.info(f"Port {port}/{proto} on {target_ip}: {port_info.get('state', 'unknown')} - {port_info.get('name', '')}")
            
            logger.info(f"Port scan completed for {target_ip}: {len(port_results)} ports found")
            return port_results
            
        except Exception as e:
            logger.error(f"Error performing port scan on {target_ip}: {e}")
            return []
    
    def send_port_scan_results(self, port_results: List[Dict[str, Any]]) -> bool:
        """Send port scan results to backend API"""
        try:
            response = self.session.post(f"{self.api_url}/network/port-scan-results", json=port_results)
            if response.status_code == 200:
                logger.info("Port scan results sent successfully")
                return True
            else:
                logger.error(f"Failed to send port scan results: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error sending port scan results: {e}")
            return False

def main():
    """Main function"""
    # Get API URL from environment or use default
    api_url = os.getenv('API_URL', 'http://localhost:5000/api')
    
    collector = SystemCollector(api_url)
    
    # Schedule collection every 10 seconds
    schedule.every(10).seconds.do(collector.collect_and_send)
    
    logger.info(f"Collector started. API endpoint: {api_url}")
    logger.info("Collecting metrics every 10 seconds...")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Collector stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
