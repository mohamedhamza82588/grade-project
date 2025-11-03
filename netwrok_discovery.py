#!/usr/bin/env python3
"""
Network Discovery Module - Auto-discover live hosts on 192.168.9.0/24
Production-ready with error handling
"""

import subprocess
import socket
import threading
from queue import Queue
import time

class NetworkDiscovery:
    """Auto-discover live hosts on network"""
    
    def __init__(self, subnet="192.168.9.0/24"):
        self.subnet = subnet
        self.live_hosts = []
        self.lock = threading.Lock()
    
    def ping_host(self, ip):
        """Ping single host to check if alive"""
        try:
            if self.is_windows():
                response = subprocess.run(
                    ['ping', '-n', '1', '-w', '500', ip],
                    capture_output=True,
                    timeout=2
                )
            else:
                response = subprocess.run(
                    ['ping', '-c', '1', '-W', '500', ip],
                    capture_output=True,
                    timeout=2
                )
            
            if response.returncode == 0:
                return True
        except Exception as e:
            pass
        
        return False
    
    def get_ip_range(self, subnet="192.168.9.0/24"):
        """Convert CIDR to IP range"""
        try:
            parts = subnet.split('/')
            base_ip = parts[0]
            ip_parts = base_ip.split('.')
            
            network_prefix = '.'.join(ip_parts[:3])
            ips = [f"{network_prefix}.{i}" for i in range(1, 255)]
            
            return ips
        except Exception as e:
            print(f"Error parsing subnet: {e}")
            return []
    
    def discover_hosts(self, progress_callback=None):
        """Discover all live hosts on network using threading"""
        print(f"🔍 Discovering hosts on {self.subnet}...")
        
        ips = self.get_ip_range(self.subnet)
        if not ips:
            return []
        
        total = len(ips)
        threads = []
        queue = Queue()
        
        # Use 20 concurrent threads for faster discovery
        for i in range(min(20, total)):
            t = threading.Thread(target=self._ping_worker, args=(queue,))
            t.daemon = True
            threads.append(t)
            t.start()
        
        # Add IPs to queue
        for idx, ip in enumerate(ips):
            queue.put((ip, idx, total))
        
        # Wait for all threads
        for t in threads:
            t.join()
        
        # Sort hosts
        self.live_hosts.sort(key=lambda x: [int(n) for n in x.split('.')])
        
        print(f"✅ Discovery complete! Found {len(self.live_hosts)} live hosts\n")
        return self.live_hosts
    
    def _ping_worker(self, queue):
        """Worker thread for pinging"""
        while True:
            try:
                ip, idx, total = queue.get_nowait()
                
                if self.ping_host(ip):
                    with self.lock:
                        self.live_hosts.append(ip)
                        print(f"  ✓ {ip} is LIVE")
            except:
                break
    
    def is_windows(self):
        """Check if running on Windows"""
        import platform
        return platform.system() == "Windows"
    
    def resolve_hostname(self, ip):
        """Try to resolve hostname"""
        try:
            return socket.gethostbyaddr(ip)[0]
        except:
            return ip

# Test
if __name__ == '__main__':
    discovery = NetworkDiscovery("192.168.9.0/24")
    hosts = discovery.discover_hosts()
    print(f"\n📊 Found {len(hosts)} hosts:")
    for host in hosts:
        print(f"  - {host}")