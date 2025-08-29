import psutil
import socket

def test_ip_detection():
    print("Testing IP address detection...")
    
    # List all network interfaces
    print("\nAll network interfaces:")
    for interface, addrs in psutil.net_if_addrs().items():
        print(f"  Interface: {interface}")
        for addr in addrs:
            if addr.family == socket.AF_INET:
                print(f"    IPv4: {addr.address}")
            elif addr.family == socket.AF_INET6:
                print(f"    IPv6: {addr.address}")
    
    # Try to find the best IP
    print("\nLooking for best IP address:")
    for interface, addrs in psutil.net_if_addrs().items():
        for addr in addrs:
            if addr.family == socket.AF_INET and not addr.address.startswith('127.'):
                print(f"  Found: {addr.address} on {interface}")
                # Check if it's a virtual interface
                is_virtual = any(virtual in interface.lower() for virtual in ['vpn', 'virtual', 'docker', 'vmware', 'hyper-v'])
                print(f"    Is virtual: {is_virtual}")
                if not is_virtual:
                    print(f"    -> Selected: {addr.address}")
                    return addr.address
    
    print("No suitable IP found")
    return None

if __name__ == "__main__":
    test_ip_detection()
