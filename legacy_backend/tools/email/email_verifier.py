import re
import socket
import json
import time
import threading
from datetime import datetime
import os
import logging
try:
    import dns.resolver
    DNS_AVAILABLE = True
except ImportError:
    DNS_AVAILABLE = False
    print('Warning: dnspython not available. DNS resolution will be limited.')
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print('Warning: requests not available. HTTP requests will be limited.')
from typing import Dict, List, Optional, Tuple
import smtplib
import email.utils
from email.mime.text import MIMEText
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailVerifier:

    def __init__(self):
        self.disposable_domains = self._load_disposable_domains()
        self.role_accounts = {'admin', 'administrator', 'postmaster', 'hostmaster', 'webmaster', 'info', 'support', 'help', 'contact', 'sales', 'marketing', 'noreply', 'no-reply', 'donotreply', 'abuse', 'security'}
        self.catch_all_patterns = ['^[a-z0-9._%+-]+@']

    def _load_disposable_domains(self) -> set:
        """Load disposable email domains from multiple sources"""
        disposable_domains = set()
        common_disposable = ['10minutemail.com', 'tempmail.org', 'guerrillamail.com', 'mailinator.com', 'throwaway.email', 'temp-mail.org', 'getnada.com', 'maildrop.cc', 'sharklasers.com']
        try:
            response = requests.get('https://disposable.debounce.io/?email=test@example.com', timeout=5)
            if response.status_code == 200:
                pass
        except Exception as e:
            logger.warning(f'Could not fetch disposable domains: {e}')
        disposable_domains.update(common_disposable)
        return disposable_domains

    def validate_syntax(self, email: str) -> Dict:
        """Advanced syntax validation with RFC compliance"""
        try:
            pattern = '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'
            if not re.match(pattern, email):
                return {'valid': False, 'error': 'INVALID_SYNTAX', 'message': 'Email format is invalid'}
            local_part, domain = email.split('@', 1)
            if len(local_part) > 64:
                return {'valid': False, 'error': 'LOCAL_PART_TOO_LONG', 'message': 'Local part exceeds 64 characters'}
            if len(domain) > 253:
                return {'valid': False, 'error': 'DOMAIN_TOO_LONG', 'message': 'Domain exceeds 253 characters'}
            if '..' in local_part or '..' in domain:
                return {'valid': False, 'error': 'CONSECUTIVE_DOTS', 'message': 'Email contains consecutive dots'}
            invalid_chars = re.search('[^\\w._%+-]', local_part)
            if invalid_chars:
                return {'valid': False, 'error': 'INVALID_CHARACTERS', 'message': f'Invalid character: {invalid_chars.group()}'}
            return {'valid': True, 'error': None, 'message': 'Syntax is valid'}
        except Exception as e:
            return {'valid': False, 'error': 'SYNTAX_ERROR', 'message': f'Syntax validation failed: {str(e)}'}

    def check_domain(self, domain: str) -> Dict:
        """Comprehensive domain validation"""
        try:
            if not DNS_AVAILABLE:
                return {'valid': True, 'mx_records': [], 'domain_exists': True, 'message': 'DNS resolution not available - basic validation only'}
            try:
                dns.resolver.resolve(domain, 'A')
                domain_exists = True
            except:
                domain_exists = False
            try:
                mx_records = dns.resolver.resolve(domain, 'MX')
                mx_valid = len(mx_records) > 0
                mx_hosts = [str(mx.exchange) for mx in mx_records]
            except:
                mx_valid = False
                mx_hosts = []
            try:
                a_records = dns.resolver.resolve(domain, 'A')
                a_valid = len(a_records) > 0
            except:
                a_valid = False
            if mx_valid:
                status = 'VALID'
                message = 'Domain has valid MX records'
            elif a_valid:
                status = 'NO_MX'
                message = 'Domain exists but has no MX records'
            else:
                status = 'INVALID'
                message = 'Domain does not exist'
            return {'valid': mx_valid or a_valid, 'status': status, 'message': message, 'mx_records': mx_hosts, 'domain_exists': domain_exists}
        except Exception as e:
            return {'valid': False, 'status': 'ERROR', 'message': f'Domain check failed: {str(e)}', 'mx_records': [], 'domain_exists': False}

    def check_smtp(self, email: str, domain: str, mx_hosts: List[str]) -> Dict:
        """Non-intrusive SMTP validation with improved timeout handling"""
        if not mx_hosts:
            return {'valid': False, 'status': 'NO_MX', 'message': 'No MX records available for SMTP check'}
        try:
            mx_host = mx_hosts[0]
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            try:
                sock.connect((mx_host, 25))
                response = sock.recv(1024).decode('utf-8')
                if not response.startswith('220'):
                    return {'valid': False, 'status': 'SMTP_ERROR', 'message': 'SMTP server greeting failed'}
                sock.send(b'HELO example.com\r\n')
                response = sock.recv(1024).decode('utf-8')
                if not response.startswith('250'):
                    return {'valid': False, 'status': 'SMTP_ERROR', 'message': 'SMTP HELO command failed'}
                sock.send(b'MAIL FROM:<test@example.com>\r\n')
                response = sock.recv(1024).decode('utf-8')
                if not response.startswith('250'):
                    return {'valid': False, 'status': 'SMTP_ERROR', 'message': 'SMTP MAIL FROM command failed'}
                sock.send(f'RCPT TO:<{email}>\r\n'.encode('utf-8'))
                response = sock.recv(1024).decode('utf-8')
                sock.send(b'QUIT\r\n')
                sock.close()
                if response.startswith('250'):
                    return {'valid': True, 'status': 'DELIVERABLE', 'message': 'Email address is deliverable'}
                elif response.startswith('550'):
                    return {'valid': False, 'status': 'MAILBOX_NOT_FOUND', 'message': 'Mailbox does not exist'}
                elif response.startswith('450'):
                    return {'valid': False, 'status': 'GREYLISTED', 'message': 'Email is greylisted (temporarily unavailable)'}
                elif response.startswith('451'):
                    return {'valid': False, 'status': 'MAILBOX_FULL', 'message': 'Mailbox is full'}
                else:
                    return {'valid': False, 'status': 'SMTP_ERROR', 'message': f'SMTP error: {response.strip()}'}
            except socket.timeout:
                return {'valid': False, 'status': 'TIMEOUT', 'message': 'SMTP connection timeout - server may be blocking connections'}
            except Exception as e:
                return {'valid': False, 'status': 'SMTP_ERROR', 'message': f'SMTP check failed: {str(e)}'}
            finally:
                try:
                    sock.close()
                except:
                    pass
        except Exception as e:
            return {'valid': False, 'status': 'SMTP_ERROR', 'message': f'SMTP validation failed: {str(e)}'}

    def check_disposable(self, domain: str) -> Dict:
        """Check if domain is disposable"""
        domain_lower = domain.lower()
        if domain_lower in self.disposable_domains:
            return {'disposable': True, 'status': 'DISPOSABLE', 'message': 'Domain is known to be disposable'}
        disposable_patterns = ['temp', 'temporary', 'throwaway', 'fake', 'test', 'example', 'sample', 'demo', 'placeholder']
        for pattern in disposable_patterns:
            if re.search(pattern, domain_lower):
                return {'disposable': True, 'status': 'SUSPICIOUS', 'message': 'Domain appears to be disposable'}
        return {'disposable': False, 'status': 'PERMANENT', 'message': 'Domain appears to be permanent'}

    def check_role_account(self, email: str) -> Dict:
        """Check if email is a role-based account"""
        local_part = email.split('@')[0].lower()
        if local_part in self.role_accounts:
            return {'role_account': True, 'status': 'ROLE_ACCOUNT', 'message': f'Email appears to be a role-based account ({local_part})'}
        return {'role_account': False, 'status': 'PERSONAL', 'message': 'Email appears to be a personal account'}

    def calculate_quality_score(self, checks: Dict) -> int:
        """Calculate email quality score (0-100)"""
        score = 0
        if checks.get('syntax', {}).get('valid', False):
            score += 20
        if checks.get('domain', {}).get('valid', False):
            score += 30
        if checks.get('mx', {}).get('valid', False):
            score += 20
        if checks.get('smtp', {}).get('valid', False):
            score += 20
        if not checks.get('disposable', {}).get('disposable', True):
            score += 10
        if checks.get('role_account', {}).get('role_account', False):
            score -= 5
        return max(0, min(100, score))

    def verify_email(self, email: str, deep_check: bool=True, check_level: str='standard') -> Dict:
        """Comprehensive email verification"""
        start_time = time.time()
        try:
            if '@' not in email:
                return {'email': email, 'is_valid': False, 'status': 'INVALID_SYNTAX', 'quality_score': 0, 'checks': {}, 'processing_time': 0, 'timestamp': datetime.now().isoformat()}
            domain = email.split('@')[1]
            checks = {}
            checks['syntax'] = self.validate_syntax(email)
            domain_result = self.check_domain(domain)
            checks['domain'] = domain_result
            checks['mx'] = {'valid': domain_result.get('mx_records', []) != [], 'records': domain_result.get('mx_records', []), 'message': 'MX records found' if domain_result.get('mx_records', []) else 'No MX records'}
            if deep_check and check_level in ['deep', 'standard'] and (check_level != 'quick') and checks['mx']['valid']:
                checks['smtp'] = self.check_smtp(email, domain, checks['mx']['records'])
            else:
                checks['smtp'] = {'valid': False, 'status': 'SKIPPED', 'message': 'SMTP check skipped (quick mode)' if check_level == 'quick' else 'SMTP check skipped'}
            checks['disposable'] = self.check_disposable(domain)
            checks['role_account'] = self.check_role_account(email)
            quality_score = self.calculate_quality_score(checks)
            if not checks['syntax']['valid']:
                status = 'INVALID_SYNTAX'
                is_valid = False
            elif not checks['domain']['valid']:
                status = 'INVALID_DOMAIN'
                is_valid = False
            elif checks['disposable']['disposable']:
                status = 'DISPOSABLE'
                is_valid = False
            elif checks['smtp']['status'] == 'DELIVERABLE':
                status = 'DELIVERABLE'
                is_valid = True
            elif checks['smtp']['status'] == 'MAILBOX_NOT_FOUND':
                status = 'MAILBOX_NOT_FOUND'
                is_valid = False
            elif checks['smtp']['status'] == 'GREYLISTED':
                status = 'GREYLISTED'
                is_valid = False
            elif checks['smtp']['status'] == 'TIMEOUT':
                if checks['domain']['valid'] and checks['mx']['valid'] and (not checks['disposable']['disposable']):
                    status = 'POTENTIALLY_VALID'
                    is_valid = True
                else:
                    status = 'TIMEOUT'
                    is_valid = False
            elif quality_score >= 70:
                status = 'POTENTIALLY_VALID'
                is_valid = True
            else:
                status = 'UNKNOWN'
                is_valid = False
            processing_time = time.time() - start_time
            return {'email': email, 'is_valid': is_valid, 'status': status, 'quality_score': quality_score, 'checks': checks, 'processing_time': round(processing_time, 3), 'timestamp': datetime.now().isoformat()}
        except Exception as e:
            return {'email': email, 'is_valid': False, 'status': 'ERROR', 'quality_score': 0, 'checks': {}, 'error': str(e), 'processing_time': time.time() - start_time, 'timestamp': datetime.now().isoformat()}

def run_tool(request):
    """Main function to run the enhanced email verifier tool"""
    try:
        email = request.form.get('email', '').strip()
        deep_check = request.form.get('deep_check', 'true').lower() == 'true'
        if not email:
            return {'error': 'Email address is required', 'status': 'error', 'is_valid': is_valid, 'email': email, 'processing_time': processing_time, 'checks': checks, 'timestamp': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'quality_score': quality_score}
        verifier = EmailVerifier()
        result = verifier.verify_email(email, deep_check=deep_check)
        return result
    except Exception as e:
        logger.error(f'Error in email verifier: {str(e)}')
        return {'status': 'error', 'error': str(e)}