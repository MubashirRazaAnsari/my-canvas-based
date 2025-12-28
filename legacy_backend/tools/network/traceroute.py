import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import socket
import subprocess
import platform
import re
import time

def run_tool(request):
    """Traceroute tool - Trace network path to destination"""
    try:
        target = request.form.get('target', '').strip()
        max_hops = request.form.get('max_hops', 30, type=int)
        timeout = request.form.get('timeout', 5, type=int)
        protocol = request.form.get('protocol', 'icmp')
        if not target:
            return {'error': 'Target host or IP is required', 'hops': hops, 'trace': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if max_hops < 1 or max_hops > 64:
            return {'error': 'Max hops must be between 1 and 64'}
        if timeout < 1 or timeout > 30:
            return {'error': 'Timeout must be between 1 and 30 seconds'}
        target = target.replace('https://', '').replace('http://', '').replace('www.', '')
        trace_results = perform_real_traceroute(target, max_hops, timeout, protocol)
        analysis = analyze_traceroute_results(trace_results)
        return {'success': True, 'message': f'Traceroute completed to {target}', 'target': target, 'protocol': protocol, 'trace_results': trace_results, 'analysis': analysis, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Traceroute failed: {str(e)}'}

def perform_real_traceroute(target, max_hops, timeout, protocol):
    """Perform real traceroute using system traceroute command"""
    if platform.system().lower() == 'windows':
        traceroute_cmd = f'tracert -h {max_hops} -w {timeout * 1000} {target}'
    else:
        traceroute_cmd = f'traceroute -m {max_hops} -w {timeout} {target}'
    try:
        result = subprocess.run(traceroute_cmd, shell=True, capture_output=True, text=True, timeout=timeout * max_hops + 30)
        trace_output = result.stdout
        if platform.system().lower() == 'windows':
            hops = parse_windows_traceroute(trace_output)
        else:
            hops = parse_unix_traceroute(trace_output)
        return {'hops': hops, 'total_hops': len(hops), 'destination_reached': any((hop.get('status') == 'destination_reached' for hop in hops)), 'total_time': f'{timeout * len(hops)}s', 'protocol': protocol}
    except subprocess.TimeoutExpired:
        return {'hops': [], 'total_hops': 0, 'destination_reached': False, 'total_time': f'{timeout * max_hops}s', 'protocol': protocol, 'error': 'Traceroute command timed out'}
    except Exception as e:
        return {'hops': [], 'total_hops': 0, 'destination_reached': False, 'total_time': '0s', 'protocol': protocol, 'error': f'Traceroute failed: {str(e)}'}

def parse_windows_traceroute(output):
    """Parse Windows tracert output"""
    hops = []
    lines = output.split('\n')
    for line in lines:
        line = line.strip()
        if not line or 'Tracing route' in line or 'Trace complete' in line:
            continue
        hop_match = re.match('^\\s*(\\d+)\\s+([\\d*]+)ms\\s+([\\d*]+)ms\\s+([\\d*]+)ms\\s+(.+)$', line)
        if hop_match:
            hop_num = int(hop_match.group(1))
            time1 = hop_match.group(2)
            time2 = hop_match.group(3)
            time3 = hop_match.group(4)
            ip_hostname = hop_match.group(5).strip()
            if '[' in ip_hostname and ']' in ip_hostname:
                hostname = ip_hostname.split('[')[0].strip()
                ip_address = ip_hostname.split('[')[1].split(']')[0].strip()
            else:
                ip_address = ip_hostname
                hostname = ip_address
            times = []
            for t in [time1, time2, time3]:
                if t != '*':
                    times.append(float(t))
            avg_latency = sum(times) / len(times) if times else None
            hop = {'hop_number': hop_num, 'ip_address': ip_address, 'hostname': hostname, 'latency_ms': round(avg_latency, 2) if avg_latency else None, 'status': 'destination_reached' if '*' not in [time1, time2, time3] else 'timeout', 'packet_loss': 0}
            hops.append(hop)
    return hops

def parse_unix_traceroute(output):
    """Parse Unix/Linux traceroute output"""
    hops = []
    lines = output.split('\n')
    for line in lines:
        line = line.strip()
        if not line or line.startswith('traceroute'):
            continue
        hop_match = re.match('^\\s*(\\d+)\\s+(.+?)\\s+([\\d.]+\\s+ms\\s+[\\d.]+\\s+ms\\s+[\\d.]+\\s+ms)', line)
        if hop_match:
            hop_num = int(hop_match.group(1))
            ip_hostname = hop_match.group(2).strip()
            times_str = hop_match.group(3)
            if '(' in ip_hostname and ')' in ip_hostname:
                hostname = ip_hostname.split('(')[0].strip()
                ip_address = ip_hostname.split('(')[1].split(')')[0].strip()
            else:
                ip_address = ip_hostname
                hostname = ip_address
            times = re.findall('([\\d.]+)\\s+ms', times_str)
            times = [float(t) for t in times if t != '*']
            avg_latency = sum(times) / len(times) if times else None
            hop = {'hop_number': hop_num, 'ip_address': ip_address, 'hostname': hostname, 'latency_ms': round(avg_latency, 2) if avg_latency else None, 'status': 'destination_reached' if len(times) == 3 else 'timeout', 'packet_loss': 0}
            hops.append(hop)
    return hops

def generate_hop_ip(hop_num):
    """Generate realistic hop IP addresses"""
    if hop_num <= 3:
        return f'192.168.{random.randint(1, 255)}.{random.randint(1, 255)}'
    elif hop_num <= 6:
        return f'10.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}'
    elif hop_num <= 10:
        return f'172.{random.randint(16, 31)}.{random.randint(1, 255)}.{random.randint(1, 255)}'
    else:
        return f'{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}'

def generate_hop_hostname(ip):
    """Generate realistic hostname for IP"""
    hostnames = [f"router-{ip.split('.')[-1]}.isp.com", f"gw-{ip.split('.')[-2]}-{ip.split('.')[-1]}.network.com", f'core-{random.randint(1, 10)}.backbone.net', f'edge-{random.randint(1, 20)}.provider.com', f'border-{random.randint(1, 5)}.as{random.randint(1000, 9999)}.net']
    return random.choice(hostnames)

def analyze_traceroute_results(trace_results):
    """Analyze traceroute results"""
    hops = trace_results['hops']
    if not hops:
        return {'error': 'No hops recorded'}
    latencies = [hop['latency_ms'] for hop in hops if hop['status'] == 'success']
    if latencies:
        min_latency = min(latencies)
        max_latency = max(latencies)
        avg_latency = sum(latencies) / len(latencies)
    else:
        min_latency = max_latency = avg_latency = 0
    analysis = {'total_hops': len(hops), 'destination_reached': trace_results['destination_reached'], 'latency_stats': {'min_ms': round(min_latency, 2), 'max_ms': round(max_latency, 2), 'avg_ms': round(avg_latency, 2)}, 'network_analysis': {'local_hops': len([h for h in hops if h['hop_number'] <= 3]), 'isp_hops': len([h for h in hops if 4 <= h['hop_number'] <= 8]), 'backbone_hops': len([h for h in hops if h['hop_number'] > 8]), 'packet_loss_detected': any((h['packet_loss'] > 0 for h in hops))}, 'performance_assessment': get_performance_assessment(avg_latency, len(hops))}
    return analysis

def get_performance_assessment(avg_latency, hop_count):
    """Assess network performance"""
    if avg_latency < 20:
        return 'Excellent'
    elif avg_latency < 50:
        return 'Good'
    elif avg_latency < 100:
        return 'Fair'
    else:
        return 'Poor'