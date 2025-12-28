import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import socket
import subprocess
import platform

def run_tool(request):
    """DNS lookup tool - Resolve domain names and IP addresses"""
    try:
        query = request.form.get('query', '').strip()
        record_type = request.form.get('record_type', 'A')
        server = request.form.get('server', '')
        if not query:
            return {'error': 'Domain or IP address is required', 'dns_results': dns_results, 'query': query, 'dns_server': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'record_type': record_type, 'additional_info': additional_info}
        query = query.replace('https://', '').replace('http://', '').replace('www.', '')
        valid_types = ['A', 'AAAA', 'CNAME', 'MX', 'NS', 'TXT', 'SOA', 'PTR']
        if record_type not in valid_types:
            return {'error': f"Invalid record type. Valid types: {', '.join(valid_types)}"}
        dns_results = perform_socket_dns_lookup(query, record_type, server)
        additional_info = get_additional_dns_info(query)
        return {'success': True, 'message': f'DNS lookup completed for {query}', 'query': query, 'record_type': record_type, 'dns_server': server or 'Default', 'dns_results': dns_results, 'additional_info': additional_info, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'DNS lookup failed: {str(e)}'}

def perform_socket_dns_lookup(query, record_type, server):
    """Perform DNS lookup using Python socket library"""
    try:
        if record_type == 'A':
            return lookup_a_record(query)
        elif record_type == 'AAAA':
            return lookup_aaaa_record(query)
        elif record_type == 'CNAME':
            return lookup_cname_record(query)
        elif record_type == 'MX':
            return lookup_mx_record(query)
        elif record_type == 'NS':
            return lookup_ns_record(query)
        elif record_type == 'TXT':
            return lookup_txt_record(query)
        else:
            return {'records': [], 'count': 0, 'status': 'Error', 'error': f"Record type '{record_type}' not supported with socket method"}
    except Exception as e:
        return {'records': [], 'count': 0, 'status': 'Error', 'error': f'DNS lookup failed: {str(e)}'}

def lookup_a_record(domain):
    """Lookup A record using socket"""
    try:
        ip = socket.gethostbyname(domain)
        return {'records': [{'type': 'A', 'value': ip, 'ttl': None, 'priority': None}], 'count': 1, 'status': 'success', 'query_time': 'N/A', 'dns_server': 'Default', 'authoritative': False}
    except socket.gaierror as e:
        return {'records': [], 'count': 0, 'status': 'Error', 'error': f'Could not resolve {domain}: {str(e)}'}

def lookup_aaaa_record(domain):
    """Lookup AAAA record using socket"""
    try:
        addrinfo = socket.getaddrinfo(domain, None, socket.AF_INET6)
        ipv6_addresses = []
        for info in addrinfo:
            ip = info[4][0]
            if ':' in ip:
                ipv6_addresses.append({'type': 'AAAA', 'value': ip, 'ttl': None, 'priority': None})
        if ipv6_addresses:
            return {'records': ipv6_addresses, 'count': len(ipv6_addresses), 'status': 'success', 'query_time': 'N/A', 'dns_server': 'Default', 'authoritative': False}
        else:
            return {'records': [], 'count': 0, 'status': 'NoAnswer', 'error': f'No AAAA records found for {domain}'}
    except socket.gaierror as e:
        return {'records': [], 'count': 0, 'status': 'Error', 'error': f'Could not resolve {domain}: {str(e)}'}

def lookup_cname_record(domain):
    """Lookup CNAME record using socket"""
    try:
        canonical_name = socket.gethostbyaddr(socket.gethostbyname(domain))[0]
        if canonical_name != domain:
            return {'records': [{'type': 'CNAME', 'value': canonical_name, 'ttl': None, 'priority': None}], 'count': 1, 'status': 'success', 'query_time': 'N/A', 'dns_server': 'Default', 'authoritative': False}
        else:
            return {'records': [], 'count': 0, 'status': 'NoAnswer', 'error': f'No CNAME record found for {domain}'}
    except socket.gaierror as e:
        return {'records': [], 'count': 0, 'status': 'Error', 'error': f'Could not resolve {domain}: {str(e)}'}

def lookup_mx_record(domain):
    """Lookup MX record using nslookup fallback"""
    try:
        cmd = f'nslookup -type=MX {domain}'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            records = parse_mx_records(result.stdout)
            return {'records': records, 'count': len(records), 'status': 'success', 'query_time': 'N/A', 'dns_server': 'Default', 'authoritative': False}
        else:
            return {'records': [], 'count': 0, 'status': 'Error', 'error': f'MX lookup failed: {result.stderr}'}
    except Exception as e:
        return {'records': [], 'count': 0, 'status': 'Error', 'error': f'MX lookup failed: {str(e)}'}

def lookup_ns_record(domain):
    """Lookup NS record using nslookup fallback"""
    try:
        cmd = f'nslookup -type=NS {domain}'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            records = parse_ns_records(result.stdout)
            return {'records': records, 'count': len(records), 'status': 'success', 'query_time': 'N/A', 'dns_server': 'Default', 'authoritative': False}
        else:
            return {'records': [], 'count': 0, 'status': 'Error', 'error': f'NS lookup failed: {result.stderr}'}
    except Exception as e:
        return {'records': [], 'count': 0, 'status': 'Error', 'error': f'NS lookup failed: {str(e)}'}

def lookup_txt_record(domain):
    """Lookup TXT record using nslookup fallback"""
    try:
        cmd = f'nslookup -type=TXT {domain}'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            records = parse_txt_records(result.stdout)
            return {'records': records, 'count': len(records), 'status': 'success', 'query_time': 'N/A', 'dns_server': 'Default', 'authoritative': False}
        else:
            return {'records': [], 'count': 0, 'status': 'Error', 'error': f'TXT lookup failed: {result.stderr}'}
    except Exception as e:
        return {'records': [], 'count': 0, 'status': 'Error', 'error': f'TXT lookup failed: {str(e)}'}

def parse_mx_records(output):
    """Parse MX records from nslookup output"""
    records = []
    lines = output.split('\n')
    for line in lines:
        line = line.strip()
        if 'mail exchanger' in line.lower():
            parts = line.split('mail exchanger =')
            if len(parts) == 2:
                priority_mx = parts[1].strip().rstrip('.')
                if ' ' in priority_mx:
                    priority, mx = priority_mx.split(' ', 1)
                    try:
                        priority = int(priority)
                    except:
                        priority = 0
                else:
                    mx = priority_mx
                    priority = 0
                records.append({'type': 'MX', 'value': mx, 'ttl': None, 'priority': priority})
    return records

def parse_ns_records(output):
    """Parse NS records from nslookup output"""
    records = []
    lines = output.split('\n')
    for line in lines:
        line = line.strip()
        if 'nameserver' in line.lower():
            ns = line.split('nameserver =')[1].strip().rstrip('.')
            records.append({'type': 'NS', 'value': ns, 'ttl': None, 'priority': None})
    return records

def parse_txt_records(output):
    """Parse TXT records from nslookup output"""
    records = []
    lines = output.split('\n')
    for line in lines:
        line = line.strip()
        if 'text' in line.lower():
            txt = line.split('text =')[1].strip().strip('"')
            records.append({'type': 'TXT', 'value': txt, 'ttl': None, 'priority': None})
    return records

def get_additional_dns_info(query):
    """Get additional DNS information using reverse lookup"""
    additional = {'reverse_dns': None, 'whois_info': None, 'geolocation': None}
    if query.replace('.', '').isdigit() and is_valid_ipv4(query):
        try:
            hostname = socket.gethostbyaddr(query)[0]
            additional['reverse_dns'] = hostname
        except:
            pass
    return additional

def is_valid_ipv4(ip):
    """Check if string is valid IPv4 address"""
    try:
        socket.inet_aton(ip)
        return True
    except socket.error:
        return False

def is_valid_ipv6(ip):
    """Check if string is valid IPv6 address"""
    try:
        socket.inet_pton(socket.AF_INET6, ip)
        return True
    except socket.error:
        return False