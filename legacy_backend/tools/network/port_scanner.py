import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import socket
import subprocess
import platform
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def run_tool(request):
    """Port scanner - Scan for open ports on target host"""
    try:
        target = request.form.get('target', '').strip()
        port_range = request.form.get('port_range', '1-1000')
        scan_type = request.form.get('scan_type', 'tcp')
        timeout = request.form.get('timeout', 3, type=int)
        if not target:
            return {'error': 'Target host or IP is required', 'scan_results': scan_results, 'port_range': port_range, 'scan_type': scan_type, 'analysis': analysis, 'target': target}
        try:
            if '-' in port_range:
                start_port, end_port = map(int, port_range.split('-'))
            else:
                start_port = end_port = int(port_range)
        except ValueError:
            return {'error': 'Invalid port range format'}
        if start_port < 1 or end_port > 65535:
            return {'error': 'Port range must be between 1 and 65535'}
        if end_port - start_port > 1000:
            return {'error': 'Port range too large (max 1000 ports)'}
        target = target.replace('https://', '').replace('http://', '').replace('www.', '')
        scan_results = perform_port_scan(target, start_port, end_port, scan_type, timeout)
        analysis = analyze_port_scan_results(scan_results)
        return {'success': True, 'message': f'Port scan completed for {target}', 'target': target, 'scan_type': scan_type, 'port_range': f'{start_port}-{end_port}', 'scan_results': scan_results, 'analysis': analysis, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Port scan failed: {str(e)}'}

def perform_port_scan(target, start_port, end_port, scan_type, timeout):
    """
    Concurrent TCP port scanner (production-ready version).
    - Returns structure: total_ports_scanned, open_ports, closed_ports, filtered_ports, scan_duration, results
    - Note: this is TCP-only. For UDP use nmap or implement raw sockets/ICMP handling.
    """
    scan_start = time.time()
    try:
        addrinfo = socket.getaddrinfo(target, None, socket.AF_UNSPEC, socket.SOCK_STREAM)
        family, socktype, proto, canonname, sockaddr = addrinfo[0]
        host_ip = sockaddr[0]
    except socket.gaierror as e:
        return {'error': f'Could not resolve hostname: {target} ({e})'}
    total_ports = end_port - start_port + 1
    if total_ports > 100:
        common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 3389, 5432, 3306, 6379, 27017, 8080, 8443]
        ports_to_scan = [p for p in common_ports if start_port <= p <= end_port]
        remaining = [p for p in range(start_port, end_port + 1) if p not in ports_to_scan]
        if remaining:
            sample = min(50, len(remaining))
            import random
            ports_to_scan.extend(random.sample(remaining, sample))
    else:
        ports_to_scan = list(range(start_port, end_port + 1))
    max_workers = min(200, len(ports_to_scan))
    results = []
    open_count = closed_count = filtered_count = 0

    def scan_one(port):
        """Return dict for a single port."""
        s = None
        try:
            s = socket.socket(family, socket.SOCK_STREAM)
            s.settimeout(timeout)
            start = time.time()
            rc = s.connect_ex((host_ip, port))
            elapsed = round((time.time() - start) * 1000, 2)
            if rc == 0:
                banner = None
                try:
                    s.settimeout(0.6)
                    banner = s.recv(1024).decode('utf-8', errors='ignore').strip() or None
                except Exception:
                    banner = None
                service = get_service_name(port)
                return {'port': port, 'state': 'open', 'service': service, 'protocol': 'tcp', 'response_time': elapsed, 'banner': banner}
            else:
                return {'port': port, 'state': 'closed', 'service': 'unknown', 'protocol': 'tcp', 'response_time': None}
        except socket.timeout:
            return {'port': port, 'state': 'filtered', 'service': 'unknown', 'protocol': 'tcp', 'response_time': None}
        except Exception as e:
            return {'port': port, 'state': 'filtered', 'service': 'unknown', 'protocol': 'tcp', 'response_time': None, 'error': str(e)}
        finally:
            if s:
                try:
                    s.close()
                except:
                    pass
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        future_to_port = {ex.submit(scan_one, p): p for p in ports_to_scan}
        for fut in as_completed(future_to_port):
            r = fut.result()
            results.append(r)
            if r['state'] == 'open':
                open_count += 1
            elif r['state'] == 'closed':
                closed_count += 1
            else:
                filtered_count += 1
    duration = round(time.time() - scan_start, 2)
    results = sorted(results, key=lambda x: x['port'])
    return {'total_ports_scanned': len(ports_to_scan), 'open_ports': open_count, 'closed_ports': closed_count, 'filtered_ports': filtered_count, 'scan_duration': f'{duration}s', 'results': results}

def get_service_name(port):
    """Get service name for common ports"""
    services = {21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS', 80: 'HTTP', 110: 'POP3', 143: 'IMAP', 443: 'HTTPS', 993: 'IMAPS', 995: 'POP3S', 3389: 'RDP', 5432: 'PostgreSQL', 3306: 'MySQL', 6379: 'Redis', 27017: 'MongoDB', 8080: 'HTTP-Alt', 8443: 'HTTPS-Alt'}
    return services.get(port, 'Unknown')

def analyze_port_scan_results(scan_results):
    """Analyze port scan results"""
    open_ports = [r for r in scan_results['results'] if r['state'] == 'open']
    security_issues = []
    for port_info in open_ports:
        port = port_info['port']
        service = port_info['service']
        if port == 23:
            security_issues.append({'port': port, 'service': service, 'issue': 'Insecure protocol', 'severity': 'High', 'description': 'Telnet transmits data in plain text'})
        elif port == 21:
            security_issues.append({'port': port, 'service': service, 'issue': 'Insecure protocol', 'severity': 'Medium', 'description': 'FTP transmits data in plain text'})
        elif port == 3389:
            security_issues.append({'port': port, 'service': service, 'issue': 'Remote access', 'severity': 'Medium', 'description': 'RDP should be secured with strong authentication'})
    services_found = {}
    for port_info in open_ports:
        service = port_info['service']
        if service != 'Unknown':
            services_found[service] = services_found.get(service, 0) + 1
    return {'security_issues': security_issues, 'services_found': services_found, 'total_open_ports': len(open_ports), 'scan_summary': {'target_reachable': len(open_ports) > 0 or scan_results['closed_ports'] > 0, 'firewall_detected': scan_results['filtered_ports'] > scan_results['closed_ports'], 'service_count': len(services_found)}}