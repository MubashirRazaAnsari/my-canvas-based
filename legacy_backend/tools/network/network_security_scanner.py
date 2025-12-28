import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import hashlib
import secrets
import base64
import socket
import ssl
import subprocess
import platform
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def run_tool(request):
    """Network security scanner - Scan for security vulnerabilities"""
    try:
        target = request.form.get('target', '').strip()
        scan_type = request.form.get('scan_type', 'basic')
        port_range = request.form.get('port_range', '1-1000')
        check_services = request.form.get('check_services', 'true').lower() == 'true'
        check_vulnerabilities = request.form.get('check_vulnerabilities', 'true').lower() == 'true'
        if not target:
            return {'error': 'Target IP or domain is required', 'scan_results': scan_results, 'port_range': port_range, 'scan_type': scan_type, 'services': services, 'vulnerabilities': vulnerabilities, 'recommendations': recommendations, 'target': target}
        try:
            if '-' in port_range:
                start_port, end_port = map(int, port_range.split('-'))
            else:
                start_port = end_port = int(port_range)
        except ValueError:
            return {'error': 'Invalid port range format'}
        scan_results = perform_real_network_scan(target, start_port, end_port, scan_type)
        if check_services:
            scan_results['services'] = check_running_services(target, scan_results.get('open_ports', []))
        if check_vulnerabilities:
            scan_results['vulnerabilities'] = check_security_vulnerabilities(target, scan_results.get('services', []))
        recommendations = generate_security_recommendations(scan_results)
        return {'success': True, 'message': f'Network security scan completed for {target}', 'target': target, 'scan_type': scan_type, 'port_range': port_range, 'scan_results': scan_results, 'recommendations': recommendations, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Network security scan failed: {str(e)}'}

def perform_real_network_scan(target, start_port, end_port, scan_type):
    """Perform real network security scan"""
    try:
        try:
            target_ip = socket.gethostbyname(target)
        except socket.gaierror:
            return {'error': f'Could not resolve hostname: {target}'}
        if scan_type == 'basic':
            ports_to_scan = get_common_ports()
        elif scan_type == 'comprehensive':
            ports_to_scan = list(range(start_port, min(end_port + 1, start_port + 1000)))
        else:
            ports_to_scan = list(range(start_port, end_port + 1))
        if len(ports_to_scan) > 1000:
            ports_to_scan = ports_to_scan[:1000]
        open_ports = scan_ports(target_ip, ports_to_scan)
        security_checks = perform_basic_security_checks(target_ip, open_ports)
        return {'target_ip': target_ip, 'ports_scanned': len(ports_to_scan), 'open_ports': open_ports, 'closed_ports': len(ports_to_scan) - len(open_ports), 'scan_duration': 'N/A', 'security_checks': security_checks, 'status': 'completed'}
    except Exception as e:
        return {'error': f'Network scan failed: {str(e)}', 'status': 'error'}

def get_common_ports():
    """Get list of common ports to scan"""
    return [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 3389, 5432, 3306, 6379, 27017, 8080, 8443, 9200, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995]

def scan_ports(target_ip, ports):
    """Scan ports using socket connections"""
    open_ports = []

    def scan_port(port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            result = sock.connect_ex((target_ip, port))
            sock.close()
            if result == 0:
                return port
            return None
        except:
            return None
    with ThreadPoolExecutor(max_workers=50) as executor:
        future_to_port = {executor.submit(scan_port, port): port for port in ports}
        for future in as_completed(future_to_port):
            result = future.result()
            if result:
                open_ports.append(result)
    return sorted(open_ports)

def perform_basic_security_checks(target_ip, open_ports):
    """Perform basic security checks"""
    checks = {'ssh_enabled': 22 in open_ports, 'telnet_enabled': 23 in open_ports, 'ftp_enabled': 21 in open_ports, 'http_enabled': 80 in open_ports, 'https_enabled': 443 in open_ports, 'rdp_enabled': 3389 in open_ports, 'database_ports': [port for port in open_ports if port in [3306, 5432, 6379, 27017]], 'web_ports': [port for port in open_ports if port in [80, 443, 8080, 8443]], 'total_open_ports': len(open_ports)}
    risks = []
    if checks['telnet_enabled']:
        risks.append('Telnet is enabled (insecure)')
    if checks['ftp_enabled']:
        risks.append('FTP is enabled (consider SFTP)')
    if checks['rdp_enabled']:
        risks.append('RDP is enabled (ensure strong authentication)')
    if len(checks['database_ports']) > 0:
        risks.append(f"Database ports open: {checks['database_ports']}")
    checks['security_risks'] = risks
    checks['risk_level'] = 'high' if len(risks) > 3 else 'medium' if len(risks) > 1 else 'low'
    return checks

def check_running_services(target_ip, open_ports):
    """Check what services are running on open ports"""
    services = []
    service_map = {21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS', 80: 'HTTP', 110: 'POP3', 143: 'IMAP', 443: 'HTTPS', 993: 'IMAPS', 995: 'POP3S', 3389: 'RDP', 5432: 'PostgreSQL', 3306: 'MySQL', 6379: 'Redis', 27017: 'MongoDB', 8080: 'HTTP-Alt', 8443: 'HTTPS-Alt', 9200: 'Elasticsearch'}
    for port in open_ports:
        service_name = service_map.get(port, 'Unknown')
        banner = get_service_banner(target_ip, port)
        services.append({'port': port, 'service': service_name, 'banner': banner, 'protocol': 'tcp'})
    return services

def get_service_banner(target_ip, port):
    """Get service banner from port"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        sock.connect((target_ip, port))
        sock.settimeout(1)
        banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
        sock.close()
        return banner if banner else None
    except:
        return None

def check_security_vulnerabilities(target_ip, services):
    """Check for common security vulnerabilities"""
    vulnerabilities = []
    for service in services:
        port = service['port']
        banner = service.get('banner', '')
        if port == 21 and 'FTP' in service['service']:
            if 'vsftpd' in banner.lower():
                vulnerabilities.append({'port': port, 'service': 'FTP', 'vulnerability': 'vsftpd backdoor (CVE-2011-2523)', 'severity': 'critical', 'description': 'vsftpd version may contain backdoor'})
        if port == 22 and 'SSH' in service['service']:
            if 'OpenSSH' in banner:
                vulnerabilities.append({'port': port, 'service': 'SSH', 'vulnerability': 'SSH version disclosure', 'severity': 'low', 'description': 'SSH version information disclosed'})
        if port == 80 and 'HTTP' in service['service']:
            vulnerabilities.append({'port': port, 'service': 'HTTP', 'vulnerability': 'HTTP service without encryption', 'severity': 'medium', 'description': 'Consider using HTTPS'})
    return vulnerabilities

def generate_security_recommendations(scan_results):
    """Generate security recommendations based on scan results"""
    recommendations = []
    if scan_results.get('error'):
        recommendations.append('Fix scan errors before proceeding')
        return recommendations
    security_checks = scan_results.get('security_checks', {})
    vulnerabilities = scan_results.get('vulnerabilities', [])
    if security_checks.get('telnet_enabled'):
        recommendations.append('Disable Telnet - use SSH instead')
    if security_checks.get('ftp_enabled'):
        recommendations.append('Consider using SFTP instead of FTP')
    if security_checks.get('rdp_enabled'):
        recommendations.append('Secure RDP with strong authentication and VPN')
    db_ports = security_checks.get('database_ports', [])
    if db_ports:
        recommendations.append(f'Secure database ports: {db_ports}')
        recommendations.append('Use firewall rules to restrict database access')
    for vuln in vulnerabilities:
        if vuln['severity'] == 'critical':
            recommendations.append(f"URGENT: Fix {vuln['vulnerability']} on port {vuln['port']}")
        elif vuln['severity'] == 'high':
            recommendations.append(f"High priority: Address {vuln['vulnerability']} on port {vuln['port']}")
    total_ports = security_checks.get('total_open_ports', 0)
    if total_ports > 20:
        recommendations.append('Consider closing unnecessary ports')
    recommendations.extend(['Implement network monitoring', 'Use intrusion detection systems', 'Regular security audits', 'Keep services updated', 'Use strong authentication'])
    return recommendations