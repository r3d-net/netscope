#!/usr/bin/env python3
"""Test script for NetScope Client"""

import netscope_client

def test_client():
    print("Testing NetScope Client...")
    
    # Create client instance
    client = netscope_client.NetScopeClient('http://localhost:5000')
    
    # Test metrics collection
    print("Collecting system metrics...")
    metrics = client.collect_system_metrics()
    
    if metrics:
        print("✅ Metrics collected successfully!")
        print(f"Hostname: {metrics['system']['hostname']}")
        print(f"IP Address: {metrics['system']['ip_address']}")
        print(f"CPU Usage: {metrics['cpu']['usage_percent']}%")
        print(f"Memory Usage: {metrics['memory']['usage_percent']}%")
        print(f"Disk Usage: {metrics['disk']['usage_percent']}%")
        print(f"Network Sent: {metrics['network']['bytes_sent']} bytes")
        print(f"Network Recv: {metrics['network']['bytes_recv']} bytes")
        
        # Test sending metrics
        print("\nTesting metrics sending...")
        success = client.send_metrics(metrics)
        if success:
            print("✅ Metrics sent successfully!")
        else:
            print("❌ Failed to send metrics")
    else:
        print("❌ Failed to collect metrics")

if __name__ == "__main__":
    test_client()
