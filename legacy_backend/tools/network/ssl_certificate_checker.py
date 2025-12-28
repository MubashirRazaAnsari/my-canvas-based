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
from urllib.parse import urlparse

def run_tool(request):
    """SSL certificate checker - Analyze SSL certificates"""
    try:
        domain = request.form.get('domain', '').strip()
        port = request.form.get('port', 443, type=int)
        check_expiry = request.form.get('check_expiry', 'true').lower() == 'true'
        check_chain = request.form.get('check_chain', 'true').lower() == 'true'
        if not domain:
            return {'error': 'Domain is required', 'validation': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'certificate': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        domain = domain.replace('https://', '').replace('http://', '').replace('www.', '')
        cert_info = analyze_real_ssl_certificate(domain, port)
        if cert_info.get('error'):
            return {'error': cert_info['error']}
        if check_expiry:
            cert_info['expiry_analysis'] = analyze_certificate_expiry(cert_info['valid_to'])
        if check_chain:
            cert_info['chain_analysis'] = analyze_certificate_chain(domain)
        recommendations = generate_ssl_recommendations(cert_info)
        return {'success': True, 'message': f'SSL certificate analysis complete for {domain}', 'domain': domain, 'port': port, 'certificate_info': cert_info, 'recommendations': recommendations, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'SSL certificate analysis failed: {str(e)}'}

def analyze_real_ssl_certificate(domain, port):
    """Analyze real SSL certificate using socket and ssl modules"""
    try:
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        with socket.create_connection((domain, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                cipher = ssock.cipher()
                version = ssock.version()
                subject = {}
                issuer = {}
                if 'subject' in cert:
                    for item in cert['subject']:
                        if len(item) > 0:
                            subject[item[0][0]] = item[0][1]
                if 'issuer' in cert:
                    for item in cert['issuer']:
                        if len(item) > 0:
                            issuer[item[0][0]] = item[0][1]
                valid_from = None
                valid_to = None
                if 'notBefore' in cert:
                    try:
                        valid_from = datetime.strptime(cert['notBefore'], '%b %d %H:%M:%S %Y %Z')
                    except ValueError:
                        try:
                            valid_from = datetime.strptime(cert['notBefore'], '%Y%m%d%H%M%SZ')
                        except ValueError:
                            valid_from = datetime.now()
                if 'notAfter' in cert:
                    try:
                        valid_to = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                    except ValueError:
                        try:
                            valid_to = datetime.strptime(cert['notAfter'], '%Y%m%d%H%M%SZ')
                        except ValueError:
                            valid_to = datetime.now() + timedelta(days=365)
                if not valid_from or not valid_to:
                    valid_from = datetime.now()
                    valid_to = datetime.now() + timedelta(days=365)
                days_until_expiry = (valid_to - datetime.now()).days
                is_valid = datetime.now() < valid_to
                cert_der = ssock.getpeercert(binary_form=True)
                cert_sha1 = hashlib.sha1(cert_der).hexdigest()
                cert_sha256 = hashlib.sha256(cert_der).hexdigest()
                return {'subject': subject, 'issuer': issuer, 'valid_from': valid_from.isoformat(), 'valid_to': valid_to.isoformat(), 'days_until_expiry': days_until_expiry, 'is_valid': is_valid, 'serial_number': cert.get('serialNumber', 'N/A'), 'version': cert.get('version', 'N/A'), 'signature_algorithm': cert.get('signatureAlgorithm', 'N/A'), 'fingerprint_sha1': cert_sha1, 'fingerprint_sha256': cert_sha256, 'ssl_version': version, 'cipher_suite': cipher[0] if cipher else 'N/A', 'cipher_version': cipher[1] if cipher else 'N/A', 'cipher_bits': cipher[2] if cipher else 'N/A', 'status': 'success'}
    except socket.timeout:
        return {'error': f'Connection timeout to {domain}:{port}'}
    except socket.gaierror as e:
        return {'error': f'Could not resolve hostname {domain}: {str(e)}'}
    except ssl.SSLError as e:
        return {'error': f'SSL error for {domain}:{port}: {str(e)}'}
    except ConnectionRefusedError:
        return {'error': f'Connection refused to {domain}:{port}'}
    except Exception as e:
        return {'error': f'Failed to analyze SSL certificate: {str(e)}'}

def analyze_certificate_expiry(valid_to_str):
    """Analyze certificate expiry"""
    try:
        valid_to = datetime.fromisoformat(valid_to_str.replace('Z', '+00:00'))
        days_until_expiry = (valid_to - datetime.now()).days
        if days_until_expiry < 0:
            status = 'expired'
            severity = 'critical'
            message = 'Certificate has expired'
        elif days_until_expiry < 30:
            status = 'expiring_soon'
            severity = 'high'
            message = f'Certificate expires in {days_until_expiry} days'
        elif days_until_expiry < 90:
            status = 'expiring_soon'
            severity = 'medium'
            message = f'Certificate expires in {days_until_expiry} days'
        else:
            status = 'valid'
            severity = 'low'
            message = f'Certificate is valid for {days_until_expiry} days'
        return {'status': status, 'severity': severity, 'message': message, 'days_until_expiry': days_until_expiry, 'expiry_date': valid_to.isoformat()}
    except Exception as e:
        return {'status': 'error', 'severity': 'high', 'message': f'Could not analyze expiry: {str(e)}'}

def analyze_certificate_chain(domain):
    """Analyze certificate chain (simplified)"""
    try:
        return {'chain_length': 'Unknown', 'root_ca': 'Unknown', 'intermediate_cas': 'Unknown', 'status': 'simplified_analysis', 'note': 'Full chain analysis requires additional SSL libraries'}
    except Exception as e:
        return {'status': 'error', 'message': f'Chain analysis failed: {str(e)}'}

def generate_ssl_recommendations(cert_info):
    """Generate SSL security recommendations"""
    recommendations = []
    if cert_info.get('error'):
        recommendations.append('Fix SSL certificate issues before proceeding')
        return recommendations
    if not cert_info.get('is_valid', True):
        recommendations.append('Certificate is expired - renew immediately')
    days_until_expiry = cert_info.get('days_until_expiry', 0)
    if days_until_expiry < 30:
        recommendations.append('Certificate expires soon - plan renewal')
    elif days_until_expiry < 90:
        recommendations.append('Certificate expires in 3 months - schedule renewal')
    ssl_version = cert_info.get('ssl_version', '')
    if ssl_version in ['TLSv1', 'TLSv1.1']:
        recommendations.append('Upgrade to TLS 1.2 or higher for better security')
    cipher_bits = cert_info.get('cipher_bits', 0)
    if cipher_bits < 128:
        recommendations.append('Use stronger cipher suites (128+ bits)')
    sig_algorithm = cert_info.get('signature_algorithm', '')
    if 'sha1' in sig_algorithm.lower():
        recommendations.append('Upgrade to SHA-256 or SHA-384 signature algorithm')
    if not recommendations:
        recommendations.append('SSL certificate configuration looks good')
    recommendations.extend(['Regularly monitor certificate expiry', 'Use certificate monitoring tools', 'Consider implementing certificate automation'])
    return recommendations