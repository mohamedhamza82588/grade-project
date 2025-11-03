#!/usr/bin/env python3
"""
Real Nmap Scanner - Actually scans discovered hosts
Production-ready with error handling
"""

import nmap
import json
from datetime import datetime
from network_discovery import NetworkDiscovery

class RealScanner:
    """Real scanner using Nmap on discovered hosts"""
    
    def __init__(self, config_file='config.json'):
        """Initialize with config"""
        try:
            with open(config_file, 'r') as f:
                self.config = json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            self.config = {
                'network': {'subnet': '192.168.9.0/24'},
                'scanner': {'common_ports': [21, 22, 23, 80, 443, 3306]}
            }
        
        self.nm = nmap.PortScanner()
        self.discovered_hosts = []
        self.scan_results = {
            'scan_id': datetime.now().strftime('%Y%m%d_%H%M%S'),
            'timestamp': datetime.now().isoformat(),
            'network': self.config['network']['subnet'],
            'status': 'running',
            'discovery_status': 'discovering...',
            'scan_status': 'pending',
            'hosts': [],
            'vulnerabilities': [],
            'summary': {}
        }
    
    def full_scan(self, progress_callback=None):
        """Complete scan: Discovery → Port Scan → Vulnerability Detection"""
        print("\n" + "="*60)
        print("🛡️  REAL SECURITY SCANNER - LIVE NETWORK SCAN")
        print("="*60)
        
        try:
            # STEP 1: Auto-discover hosts
            print("\n[STEP 1/3] Auto-Discovering Hosts on Network...")
            self.scan_results['discovery_status'] = 'in_progress'
            
            discovery = NetworkDiscovery(self.config['network']['subnet'])
            self.discovered_hosts = discovery.discover_hosts()
            
            if not self.discovered_hosts:
                self.scan_results['discovery_status'] = 'no_hosts_found'
                print("⚠️  No live hosts discovered")
                return self.scan_results
            
            self.scan_results['discovery_status'] = 'complete'
            self.scan_results['hosts_discovered'] = len(self.discovered_hosts)
            print(f"✅ Found {len(self.discovered_hosts)} live hosts\n")
            
            # STEP 2: Scan each discovered host
            print("[STEP 2/3] Scanning Discovered Hosts...")
            self.scan_results['scan_status'] = 'in_progress'
            
            for idx, host_ip in enumerate(self.discovered_hosts, 1):
                print(f"\n  [{idx}/{len(self.discovered_hosts)}] Scanning {host_ip}...")
                host_result = self._scan_single_host(host_ip)
                self.scan_results['hosts'].append(host_result)
            
            self.scan_results['scan_status'] = 'complete'
            print("\n✅ Port scanning complete\n")
            
            # STEP 3: Vulnerability detection
            print("[STEP 3/3] Analyzing Vulnerabilities...")
            for host in self.scan_results['hosts']:
                vulns = self._detect_vulnerabilities(host)
                self.scan_results['vulnerabilities'].extend(vulns)
            
            self.scan_results['summary'] = self._generate_summary()
            self.scan_results['status'] = 'complete'
            
            print(f"✅ Analysis complete! Found {len(self.scan_results['vulnerabilities'])} potential issues\n")
            print("="*60)
            
            return self.scan_results
        
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def _scan_single_host(self, ip):
        """Scan individual host with real Nmap"""
        result = {
            'ip': ip,
            'hostname': self._resolve_hostname(ip),
            'status': 'unknown',
            'open_ports': [],
            'services': [],
            'scan_time': datetime.now().isoformat()
        }
        
        try:
            ports = ','.join(map(str, self.config['scanner'].get('common_ports', [21, 22, 23, 80, 443, 3306])))
            args = '-sV -sC'
            
            print(f"    ➤ Running Nmap on {ip}...")
            self.nm.scan(
                ip,
                ports,
                arguments=args,
                timeout=self.config['scanner'].get('timeout', 10)
            )
            
            if ip in self.nm.all_hosts():
                result['status'] = self.nm[ip].state()
                
                for proto in self.nm[ip].all_protocols():
                    for port in self.nm[ip][proto].keys():
                        port_info = self.nm[ip][proto][port]
                        
                        if port_info['state'] == 'open':
                            result['open_ports'].append(port)
                            
                            service_info = {
                                'port': port,
                                'protocol': proto,
                                'service': port_info.get('name', 'unknown'),
                                'product': port_info.get('product', ''),
                                'version': port_info.get('version', ''),
                                'state': port_info['state']
                            }
                            result['services'].append(service_info)
                
                print(f"    ✓ Found {len(result['open_ports'])} open ports")
            else:
                result['status'] = 'down'
                print(f"    ○ Host appears down")
        
        except Exception as e:
            result['status'] = 'error'
            result['error'] = str(e)
            print(f"    ✗ Error scanning {ip}: {str(e)}")
        
        return result
    
    def _resolve_hostname(self, ip):
        """Resolve hostname"""
        try:
            return __import__('socket').gethostbyaddr(ip)[0]
        except:
            return ip
    
    def _detect_vulnerabilities(self, host):
        """Detect vulnerabilities based on actual scan results"""
        vulns = []
        
        if 23 in host['open_ports']:
            vulns.append({
                'severity': 'critical',
                'type': 'Telnet Service (Port 23)',
                'host': host['ip'],
                'port': 23,
                'description': 'Telnet transmits credentials in plaintext',
                'cvss': 9.8,
                'commands': [
                    'sudo systemctl stop telnetd',
                    'sudo systemctl disable telnetd'
                ]
            })
        
        if 21 in host['open_ports']:
            vulns.append({
                'severity': 'high',
                'type': 'FTP Service (Port 21)',
                'host': host['ip'],
                'port': 21,
                'description': 'FTP credentials transmitted in plaintext',
                'cvss': 7.5,
                'commands': [
                    'sudo systemctl stop vsftpd',
                    'sudo systemctl disable vsftpd'
                ]
            })
        
        if 80 in host['open_ports'] and 443 not in host['open_ports']:
            vulns.append({
                'severity': 'medium',
                'type': 'Unencrypted HTTP (Port 80)',
                'host': host['ip'],
                'port': 80,
                'description': 'Web traffic not encrypted',
                'cvss': 5.3,
                'commands': [
                    'sudo apt install certbot',
                    'sudo certbot certonly --standalone'
                ]
            })
        
        if 3306 in host['open_ports']:
            vulns.append({
                'severity': 'medium',
                'type': 'MySQL Remote Access (Port 3306)',
                'host': host['ip'],
                'port': 3306,
                'description': 'Database accessible from network',
                'cvss': 5.0,
                'commands': [
                    'sudo nano /etc/mysql/mysql.conf.d/mysqld.cnf',
                    'bind-address = 127.0.0.1'
                ]
            })
        
        return vulns
    
    def _generate_summary(self):
        """Generate scan summary"""
        total_hosts = len(self.scan_results['hosts'])
        hosts_up = sum(1 for h in self.scan_results['hosts'] if h['status'] == 'up')
        total_ports = sum(len(h['open_ports']) for h in self.scan_results['hosts'])
        
        critical = sum(1 for v in self.scan_results['vulnerabilities'] if v['severity'] == 'critical')
        high = sum(1 for v in self.scan_results['vulnerabilities'] if v['severity'] == 'high')
        medium = sum(1 for v in self.scan_results['vulnerabilities'] if v['severity'] == 'medium')
        low = sum(1 for v in self.scan_results['vulnerabilities'] if v['severity'] == 'low')
        
        max_points = 100
        deductions = (critical * 30) + (high * 15) + (medium * 5) + (low * 2)
        security_score = max(0, max_points - deductions)
        
        return {
            'total_hosts_discovered': total_hosts,
            'hosts_up': hosts_up,
            'total_open_ports': total_ports,
            'total_vulnerabilities': len(self.scan_results['vulnerabilities']),
            'critical': critical,
            'high': high,
            'medium': medium,
            'low': low,
            'security_score': security_score,
            'scan_time': datetime.now().isoformat()
        }