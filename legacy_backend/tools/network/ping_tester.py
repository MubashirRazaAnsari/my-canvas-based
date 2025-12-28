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
    """Ping tester - Test network connectivity and latency"""
    try:
        target = request.form.get('target', '').strip()
        count = request.form.get('count', 4, type=int)
        timeout = request.form.get('timeout', 5, type=int)
        packet_size = request.form.get('packet_size', 32, type=int)
        if not target:
            return {'error': 'Target host or IP is required', 'target': target, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'ping_results': ping_results}
        if count < 1 or count > 100:
            return {'error': 'Count must be between 1 and 100'}
        if timeout < 1 or timeout > 30:
            return {'error': 'Timeout must be between 1 and 30 seconds'}
        target = target.replace('https://', '').replace('http://', '').replace('www.', '')
        ping_results = perform_real_ping(target, count, timeout, packet_size)
        stats = calculate_ping_statistics(ping_results)
        return {'success': True, 'message': f'Ping test completed for {target}', 'target': target, 'ping_results': ping_results, 'statistics': stats, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Ping test failed: {str(e)}'}

def perform_real_ping(target, count, timeout, packet_size):
    """Perform real ping using system ping command"""
    results = []
    if platform.system().lower() == 'windows':
        ping_cmd = f'ping -n {count} -w {timeout * 1000} -l {packet_size} {target}'
    else:
        ping_cmd = f'ping -c {count} -W {timeout} -s {packet_size} {target}'
    try:
        result = subprocess.run(ping_cmd, shell=True, capture_output=True, text=True, timeout=timeout * count + 10)
        ping_output = result.stdout
        if platform.system().lower() == 'windows':
            results = parse_windows_ping(ping_output, count)
        else:
            results = parse_unix_ping(ping_output, count)
    except subprocess.TimeoutExpired:
        for i in range(count):
            results.append({'sequence': i + 1, 'success': False, 'response_time': None, 'ttl': None, 'packet_size': packet_size, 'timestamp': datetime.now().isoformat(), 'error': 'Ping command timed out'})
    except Exception as e:
        for i in range(count):
            results.append({'sequence': i + 1, 'success': False, 'response_time': None, 'ttl': None, 'packet_size': packet_size, 'timestamp': datetime.now().isoformat(), 'error': f'Ping failed: {str(e)}'})
    return results

def parse_windows_ping(output, count):
    """Parse Windows ping output"""
    results = []
    lines = output.split('\n')
    for i, line in enumerate(lines):
        if 'Reply from' in line or 'time=' in line:
            time_match = re.search('time[<=](\\d+)ms', line)
            ttl_match = re.search('TTL=(\\d+)', line)
            if time_match:
                response_time = float(time_match.group(1))
                ttl = int(ttl_match.group(1)) if ttl_match else None
                results.append({'sequence': len(results) + 1, 'success': True, 'response_time': response_time, 'ttl': ttl, 'packet_size': 32, 'timestamp': datetime.now().isoformat()})
        elif 'Request timed out' in line or 'Destination host unreachable' in line:
            results.append({'sequence': len(results) + 1, 'success': False, 'response_time': None, 'ttl': None, 'packet_size': 32, 'timestamp': datetime.now().isoformat(), 'error': 'Request timed out'})
    while len(results) < count:
        results.append({'sequence': len(results) + 1, 'success': False, 'response_time': None, 'ttl': None, 'packet_size': 32, 'timestamp': datetime.now().isoformat(), 'error': 'No response'})
    return results[:count]

def parse_unix_ping(output, count):
    """Parse Unix/Linux ping output"""
    results = []
    lines = output.split('\n')
    for line in lines:
        if 'time=' in line and 'icmp_seq=' in line:
            seq_match = re.search('icmp_seq=(\\d+)', line)
            time_match = re.search('time=([\\d.]+)', line)
            ttl_match = re.search('ttl=(\\d+)', line)
            if seq_match and time_match:
                sequence = int(seq_match.group(1))
                response_time = float(time_match.group(1))
                ttl = int(ttl_match.group(1)) if ttl_match else None
                results.append({'sequence': sequence, 'success': True, 'response_time': response_time, 'ttl': ttl, 'packet_size': 32, 'timestamp': datetime.now().isoformat()})
        elif 'no answer' in line or 'timeout' in line:
            results.append({'sequence': len(results) + 1, 'success': False, 'response_time': None, 'ttl': None, 'packet_size': 32, 'timestamp': datetime.now().isoformat(), 'error': 'No answer'})
    while len(results) < count:
        results.append({'sequence': len(results) + 1, 'success': False, 'response_time': None, 'ttl': None, 'packet_size': 32, 'timestamp': datetime.now().isoformat(), 'error': 'No response'})
    return results[:count]

def calculate_ping_statistics(results):
    """Calculate ping statistics"""
    successful_pings = [r for r in results if r['success']]
    failed_pings = [r for r in results if not r['success']]
    if successful_pings:
        response_times = [r['response_time'] for r in successful_pings]
        min_time = min(response_times)
        max_time = max(response_times)
        avg_time = sum(response_times) / len(response_times)
        packet_loss = len(failed_pings) / len(results) * 100
        return {'total_packets': len(results), 'successful_packets': len(successful_pings), 'failed_packets': len(failed_pings), 'packet_loss_percentage': round(packet_loss, 1), 'min_response_time': round(min_time, 2), 'max_response_time': round(max_time, 2), 'avg_response_time': round(avg_time, 2), 'connection_status': 'Good' if packet_loss < 5 else 'Poor' if packet_loss > 20 else 'Fair'}
    else:
        return {'total_packets': len(results), 'successful_packets': 0, 'failed_packets': len(failed_pings), 'packet_loss_percentage': 100.0, 'min_response_time': None, 'max_response_time': None, 'avg_response_time': None, 'connection_status': 'Failed'}