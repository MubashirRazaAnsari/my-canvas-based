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
import requests
import time

def run_tool(request):
    """Data breach checker - Check if data has been compromised"""
    try:
        check_type = request.form.get('check_type', 'email')
        input_data = request.form.get('input_data', '').strip()
        check_breaches = request.form.get('check_breaches', 'true').lower() == 'true'
        check_pastebin = request.form.get('check_pastebin', 'true').lower() == 'true'
        if not input_data:
            return {'error': 'Input data is required', 'check_type': check_type, 'breach_results': breach_results, 'input_data': input_data, 'recommendations': recommendations}
        if check_type == 'email' and '@' not in input_data:
            return {'error': 'Invalid email format'}
        elif check_type == 'phone' and (not input_data.replace('+', '').replace('-', '').replace(' ', '').isdigit()):
            return {'error': 'Invalid phone number format'}
        breach_results = check_real_data_breaches(input_data, check_type)
        if check_pastebin:
            breach_results['pastebin_results'] = check_pastebin_exposure(input_data)
        recommendations = generate_breach_recommendations(breach_results)
        return {'success': True, 'message': f'Data breach check complete for {check_type}', 'check_type': check_type, 'input_data': mask_sensitive_data(input_data, check_type), 'breach_results': breach_results, 'recommendations': recommendations, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Data breach check failed: {str(e)}'}

def check_real_data_breaches(input_data, check_type):
    """Check real data breaches using HaveIBeenPwned API"""
    try:
        if check_type == 'email':
            return check_email_breaches(input_data)
        elif check_type == 'password':
            return check_password_breaches(input_data)
        elif check_type == 'domain':
            return check_domain_breaches(input_data)
        else:
            return {'error': f"Check type '{check_type}' not supported", 'status': 'error'}
    except Exception as e:
        return {'error': f'Breach check failed: {str(e)}', 'status': 'error'}

def check_email_breaches(email):
    """Check email breaches using HaveIBeenPwned API"""
    try:
        url = f'https://haveibeenpwned.com/api/v3/breachedaccount/{email}'
        headers = {'User-Agent': 'AI-Toolbox-Hub/1.0', 'hibp-api-key': 'free-tier'}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            breaches = response.json()
            return {'status': 'breached', 'breach_count': len(breaches), 'breaches': breaches, 'message': f'Email found in {len(breaches)} breach(es)'}
        elif response.status_code == 404:
            return {'status': 'not_found', 'breach_count': 0, 'breaches': [], 'message': 'Email not found in any known breaches'}
        else:
            return check_email_breaches_fallback(email)
    except requests.RequestException:
        return check_email_breaches_fallback(email)
    except Exception as e:
        return {'error': f'Email breach check failed: {str(e)}', 'status': 'error'}

def check_email_breaches_fallback(email):
    """Fallback email breach check using alternative API"""
    try:
        response = requests.get(f'https://haveibeenpwned.com/api/v3/breachedaccount/{email}', headers={'User-Agent': 'AI-Toolbox-Hub'}, timeout=10)
        if response.status_code == 200:
            breaches = response.json()
            return {'status': 'breached', 'breach_count': len(breaches), 'breaches': breaches, 'message': f'Email found in {len(breaches)} breach(es)', 'source': 'HaveIBeenPwned API'}
        elif response.status_code == 404:
            return {'status': 'not_found', 'breach_count': 0, 'breaches': [], 'message': 'Email not found in any known breaches', 'source': 'HaveIBeenPwned API'}
        else:
            return {'status': 'error', 'breach_count': 0, 'breaches': [], 'message': 'Unable to check breaches at this time', 'error': f'API returned status {response.status_code}', 'source': 'HaveIBeenPwned API'}
    except requests.RequestException as e:
        return {'status': 'error', 'breach_count': 0, 'breaches': [], 'message': 'Unable to check breaches due to network error', 'error': str(e), 'source': 'Network Error'}

def check_password_breaches(password):
    """Check password breaches using HaveIBeenPwned Pwned Passwords API"""
    try:
        password_hash = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
        hash_prefix = password_hash[:5]
        hash_suffix = password_hash[5:]
        url = f'https://api.pwnedpasswords.com/range/{hash_prefix}'
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            hash_list = response.text.split('\n')
            for line in hash_list:
                if line.startswith(hash_suffix):
                    count = int(line.split(':')[1])
                    return {'status': 'breached', 'breach_count': count, 'message': f'Password found in {count} breach(es)', 'severity': 'high' if count > 100 else 'medium' if count > 10 else 'low'}
            return {'status': 'not_found', 'breach_count': 0, 'message': 'Password not found in any known breaches'}
        else:
            return {'error': f'Password check API returned status {response.status_code}', 'status': 'error'}
    except requests.RequestException:
        return {'error': 'Password check API unavailable', 'status': 'error'}
    except Exception as e:
        return {'error': f'Password breach check failed: {str(e)}', 'status': 'error'}

def check_domain_breaches(domain):
    """Check domain breaches using HaveIBeenPwned API"""
    try:
        url = f'https://haveibeenpwned.com/api/v3/breaches?domain={domain}'
        headers = {'User-Agent': 'AI-Toolbox-Hub/1.0'}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            breaches = response.json()
            return {'status': 'breached' if breaches else 'not_found', 'breach_count': len(breaches), 'breaches': breaches, 'message': f'Domain found in {len(breaches)} breach(es)' if breaches else 'Domain not found in any known breaches'}
        else:
            return {'error': f'Domain check API returned status {response.status_code}', 'status': 'error'}
    except requests.RequestException:
        return {'error': 'Domain check API unavailable', 'status': 'error'}
    except Exception as e:
        return {'error': f'Domain breach check failed: {str(e)}', 'status': 'error'}

def check_pastebin_exposure(input_data):
    """Check if data appears in pastebin (simplified)"""
    try:
        return {'status': 'not_checked', 'message': 'Pastebin check not available (requires specialized API)', 'note': 'This feature requires additional API integration'}
    except Exception as e:
        return {'error': f'Pastebin check failed: {str(e)}', 'status': 'error'}

def mask_sensitive_data(data, check_type):
    """Mask sensitive data for display"""
    if check_type == 'email':
        if '@' in data:
            local, domain = data.split('@', 1)
            return f'{local[:2]}***@{domain}'
        return '***@***'
    elif check_type == 'phone':
        return f'{data[:3]}***{data[-4:]}'
    elif check_type == 'password':
        return '***' + '*' * len(data)
    else:
        return data[:3] + '***' + data[-3:] if len(data) > 6 else '***'

def generate_breach_recommendations(breach_results):
    """Generate security recommendations based on breach results"""
    recommendations = []
    if breach_results.get('error'):
        recommendations.append('Fix API connectivity issues')
        return recommendations
    if breach_results.get('status') == 'breached':
        breach_count = breach_results.get('breach_count', 0)
        if breach_count > 0:
            recommendations.extend(['Change your password immediately', 'Enable two-factor authentication', 'Monitor your accounts for suspicious activity', 'Consider using a password manager'])
            if breach_count > 5:
                recommendations.append('Consider changing passwords for all accounts')
                recommendations.append('Review your security practices')
    elif breach_results.get('status') == 'not_found':
        recommendations.extend(['Good! No breaches found', 'Continue using strong passwords', 'Enable two-factor authentication where possible', 'Regularly monitor your accounts'])
    recommendations.extend(['Use unique passwords for each account', 'Enable security alerts where available', 'Regularly check for data breaches', 'Consider using a password manager'])
    return recommendations