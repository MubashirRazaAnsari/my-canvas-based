import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import socket
import subprocess
import platform
import requests
import time
import threading

def run_tool(request):
    """Bandwidth tester - Test network bandwidth and speed"""
    try:
        test_type = request.form.get('test_type', 'download')
        duration = request.form.get('duration', 10, type=int)
        server_location = request.form.get('server_location', 'auto')
        if duration < 5 or duration > 60:
            return {'error': 'Duration must be between 5 and 60 seconds', 'test_results': test_results, 'test_type': test_type, 'duration': duration, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        test_results = perform_real_bandwidth_test(test_type, duration, server_location)
        analysis = analyze_bandwidth_results(test_results)
        return {'success': True, 'message': f'Bandwidth test completed ({test_type})', 'test_type': test_type, 'duration': duration, 'server_location': server_location, 'test_results': test_results, 'analysis': analysis, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Bandwidth test failed: {str(e)}'}

def perform_real_bandwidth_test(test_type, duration, server_location):
    """Perform real bandwidth test using HTTP requests"""
    try:
        if test_type == 'download':
            return perform_download_test(duration)
        elif test_type == 'upload':
            return perform_upload_test(duration)
        elif test_type == 'both':
            download_result = perform_download_test(duration // 2)
            upload_result = perform_upload_test(duration // 2)
            return {'test_type': 'both', 'duration_seconds': duration, 'download': download_result, 'upload': upload_result, 'combined_speed_mbps': (download_result.get('avg_speed_mbps', 0) + upload_result.get('avg_speed_mbps', 0)) / 2}
        else:
            return {'error': 'Invalid test type'}
    except Exception as e:
        return {'error': f'Bandwidth test failed: {str(e)}'}

def perform_download_test(duration):
    """Perform real download speed test"""
    try:
        test_urls = ['https://github.com/microsoft/vscode/raw/main/package.json', 'https://raw.githubusercontent.com/torvalds/linux/master/README', 'https://github.com/microsoft/vscode/raw/main/.gitignore']
        total_bytes = 0
        start_time = time.time()
        end_time = start_time + duration
        measurements = []
        while time.time() < end_time:
            for url in test_urls:
                if time.time() >= end_time:
                    break
                try:
                    response = requests.get(url, stream=True, timeout=5)
                    if response.status_code == 200:
                        chunk_start = time.time()
                        chunk_bytes = 0
                        for chunk in response.iter_content(chunk_size=8192):
                            if time.time() >= end_time:
                                break
                            chunk_bytes += len(chunk)
                            total_bytes += len(chunk)
                        chunk_time = time.time() - chunk_start
                        if chunk_time > 0:
                            speed_mbps = chunk_bytes * 8 / (chunk_time * 1000000)
                            measurements.append(speed_mbps)
                except requests.RequestException:
                    continue
        actual_duration = time.time() - start_time
        if measurements:
            avg_speed = sum(measurements) / len(measurements)
            max_speed = max(measurements)
            min_speed = min(measurements)
        else:
            avg_speed = max_speed = min_speed = 0
        return {'test_type': 'download', 'duration_seconds': actual_duration, 'total_bytes': total_bytes, 'avg_speed_mbps': round(avg_speed, 2), 'max_speed_mbps': round(max_speed, 2), 'min_speed_mbps': round(min_speed, 2), 'measurements': len(measurements), 'status': 'success'}
    except Exception as e:
        return {'test_type': 'download', 'duration_seconds': duration, 'error': f'Download test failed: {str(e)}', 'status': 'error'}

def perform_upload_test(duration):
    """Perform real upload speed test using a test service"""
    try:
        test_data_size = 1024 * 1024
        test_data = b'0' * test_data_size
        upload_url = 'https://httpbin.org/post'
        total_bytes = 0
        start_time = time.time()
        end_time = start_time + duration
        measurements = []
        while time.time() < end_time:
            try:
                upload_start = time.time()
                response = requests.post(upload_url, data=test_data, timeout=10, headers={'Content-Type': 'application/octet-stream'})
                upload_time = time.time() - upload_start
                if response.status_code == 200 and upload_time > 0:
                    speed_mbps = test_data_size * 8 / (upload_time * 1000000)
                    measurements.append(speed_mbps)
                    total_bytes += test_data_size
            except requests.RequestException:
                continue
        actual_duration = time.time() - start_time
        if measurements:
            avg_speed = sum(measurements) / len(measurements)
            max_speed = max(measurements)
            min_speed = min(measurements)
        else:
            avg_speed = max_speed = min_speed = 0
        return {'test_type': 'upload', 'duration_seconds': actual_duration, 'total_bytes': total_bytes, 'avg_speed_mbps': round(avg_speed, 2), 'max_speed_mbps': round(max_speed, 2), 'min_speed_mbps': round(min_speed, 2), 'measurements': len(measurements), 'status': 'success'}
    except Exception as e:
        return {'test_type': 'upload', 'duration_seconds': duration, 'error': f'Upload test failed: {str(e)}', 'status': 'error'}

def analyze_bandwidth_results(results):
    """Analyze bandwidth test results"""
    if results.get('error'):
        return {'rating': 'Failed', 'recommendations': ['Check your internet connection', 'Try again later'], 'issues': [results['error']]}
    if results.get('test_type') == 'both':
        download_speed = results.get('download', {}).get('avg_speed_mbps', 0)
        upload_speed = results.get('upload', {}).get('avg_speed_mbps', 0)
        combined_speed = results.get('combined_speed_mbps', 0)
        if combined_speed >= 100:
            rating = 'Excellent'
        elif combined_speed >= 50:
            rating = 'Good'
        elif combined_speed >= 25:
            rating = 'Fair'
        else:
            rating = 'Poor'
        recommendations = []
        if download_speed < upload_speed * 0.5:
            recommendations.append('Download speed is significantly lower than upload')
        if combined_speed < 25:
            recommendations.append('Consider upgrading your internet plan')
        return {'rating': rating, 'download_rating': get_speed_rating(download_speed), 'upload_rating': get_speed_rating(upload_speed), 'recommendations': recommendations, 'summary': f'Combined speed: {combined_speed:.1f} Mbps'}
    else:
        speed = results.get('avg_speed_mbps', 0)
        return {'rating': get_speed_rating(speed), 'recommendations': get_speed_recommendations(speed), 'summary': f'Average speed: {speed:.1f} Mbps'}

def get_speed_rating(speed_mbps):
    """Get speed rating based on Mbps"""
    if speed_mbps >= 100:
        return 'Excellent'
    elif speed_mbps >= 50:
        return 'Good'
    elif speed_mbps >= 25:
        return 'Fair'
    elif speed_mbps >= 10:
        return 'Poor'
    else:
        return 'Very Poor'

def get_speed_recommendations(speed_mbps):
    """Get recommendations based on speed"""
    recommendations = []
    if speed_mbps < 10:
        recommendations.extend(['Consider upgrading your internet plan', 'Check for network congestion', 'Contact your ISP if issues persist'])
    elif speed_mbps < 25:
        recommendations.extend(['Speed is adequate for basic browsing', 'Consider upgrading for streaming or gaming'])
    elif speed_mbps < 50:
        recommendations.extend(['Good speed for most activities', 'Suitable for HD streaming'])
    else:
        recommendations.append('Excellent speed for all activities')
    return recommendations