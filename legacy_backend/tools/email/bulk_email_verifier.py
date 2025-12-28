import csv
import io
import re
import socket
import json
import time
import threading
import asyncio
from datetime import datetime
import os
import logging
from typing import Dict, List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import queue
import uuid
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
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BulkEmailVerifier:

    def __init__(self, max_workers: int=10):
        self.max_workers = max_workers
        self.disposable_domains = self._load_disposable_domains()
        self.role_accounts = {'admin', 'administrator', 'postmaster', 'hostmaster', 'webmaster', 'info', 'support', 'help', 'contact', 'sales', 'marketing', 'noreply', 'no-reply', 'donotreply', 'abuse', 'security'}

    def _load_disposable_domains(self) -> set:
        """Load disposable email domains"""
        disposable_domains = set()
        common_disposable = ['10minutemail.com', 'tempmail.org', 'guerrillamail.com', 'mailinator.com', 'throwaway.email', 'temp-mail.org', 'getnada.com', 'maildrop.cc', 'sharklasers.com']
        disposable_domains.update(common_disposable)
        return disposable_domains

    def validate_syntax(self, email: str) -> Dict:
        """Validate email syntax"""
        try:
            pattern = '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'
            if not re.match(pattern, email):
                return {'valid': False, 'error': 'INVALID_SYNTAX', 'message': 'Email format is invalid'}
            local_part, domain = email.split('@', 1)
            if len(local_part) > 64 or len(domain) > 253:
                return {'valid': False, 'error': 'TOO_LONG', 'message': 'Email parts exceed length limits'}
            if '..' in local_part or '..' in domain:
                return {'valid': False, 'error': 'CONSECUTIVE_DOTS', 'message': 'Email contains consecutive dots'}
            return {'valid': True, 'error': None, 'message': 'Syntax is valid'}
        except Exception as e:
            return {'valid': False, 'error': 'SYNTAX_ERROR', 'message': f'Syntax validation failed: {str(e)}'}

    def check_domain(self, domain: str) -> Dict:
        """Check domain validity"""
        try:
            if not DNS_AVAILABLE:
                return {'valid': True, 'mx_records': [], 'domain_exists': True, 'message': 'DNS resolution not available - basic validation only'}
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
            return {'valid': mx_valid or a_valid, 'mx_records': mx_hosts, 'domain_exists': a_valid}
        except Exception as e:
            return {'valid': False, 'mx_records': [], 'domain_exists': False, 'error': str(e)}

    def check_smtp_quick(self, email: str, mx_hosts: List[str]) -> Dict:
        """Quick SMTP check (connection only)"""
        if not mx_hosts:
            return {'valid': False, 'status': 'NO_MX', 'message': 'No MX records available'}
        try:
            mx_host = mx_hosts[0]
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            try:
                sock.connect((mx_host, 25))
                response = sock.recv(1024).decode('utf-8')
                if response.startswith('220'):
                    return {'valid': True, 'status': 'CONNECTED', 'message': 'SMTP server is reachable'}
                else:
                    return {'valid': False, 'status': 'SMTP_ERROR', 'message': 'SMTP server greeting failed'}
            except socket.timeout:
                return {'valid': False, 'status': 'TIMEOUT', 'message': 'SMTP connection timeout'}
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
            score += 25
        if checks.get('domain', {}).get('valid', False):
            score += 35
        if checks.get('mx', {}).get('valid', False):
            score += 25
        if checks.get('smtp', {}).get('valid', False):
            score += 15
        if not checks.get('disposable', {}).get('disposable', True):
            score += 10
        if checks.get('role_account', {}).get('role_account', False):
            score -= 5
        return max(0, min(100, score))

    def verify_single_email(self, email: str, deep_check: bool=True) -> Dict:
        """Verify a single email address"""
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
            if deep_check and checks['mx']['valid']:
                checks['smtp'] = self.check_smtp_quick(email, checks['mx']['records'])
            else:
                checks['smtp'] = {'valid': False, 'status': 'SKIPPED', 'message': 'SMTP check skipped'}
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
            elif checks['smtp']['status'] == 'CONNECTED':
                status = 'DELIVERABLE'
                is_valid = True
            else:
                status = 'UNKNOWN'
                is_valid = quality_score >= 70
            processing_time = time.time() - start_time
            return {'email': email, 'is_valid': is_valid, 'status': status, 'quality_score': quality_score, 'checks': checks, 'processing_time': round(processing_time, 3), 'timestamp': datetime.now().isoformat()}
        except Exception as e:
            return {'email': email, 'is_valid': False, 'status': 'ERROR', 'quality_score': 0, 'checks': {}, 'error': str(e), 'processing_time': time.time() - start_time, 'timestamp': datetime.now().isoformat()}

    def verify_bulk_emails(self, emails: List[str], deep_check: bool=True) -> Dict:
        """Verify multiple emails with parallel processing"""
        start_time = time.time()
        results = []
        progress = {'total': len(emails), 'processed': 0, 'completed': 0, 'errors': 0}
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_email = {executor.submit(self.verify_single_email, email, deep_check): email for email in emails}
            for future in as_completed(future_to_email):
                try:
                    result = future.result()
                    results.append(result)
                    progress['completed'] += 1
                    if result['status'] == 'ERROR':
                        progress['errors'] += 1
                except Exception as e:
                    email = future_to_email[future]
                    results.append({'email': email, 'is_valid': False, 'status': 'ERROR', 'quality_score': 0, 'checks': {}, 'error': str(e), 'processing_time': 0, 'timestamp': datetime.now().isoformat()})
                    progress['completed'] += 1
                    progress['errors'] += 1
                progress['processed'] = progress['completed']
        total_emails = len(results)
        valid_emails = len([r for r in results if r['is_valid']])
        invalid_emails = len([r for r in results if not r['is_valid']])
        disposable_emails = len([r for r in results if r['status'] == 'DISPOSABLE'])
        processing_time = time.time() - start_time
        return {'results': results, 'statistics': {'total_emails': total_emails, 'valid_emails': valid_emails, 'invalid_emails': invalid_emails, 'disposable_emails': disposable_emails, 'valid_percentage': round(valid_emails / total_emails * 100, 2) if total_emails > 0 else 0, 'processing_time': round(processing_time, 3)}, 'progress': progress, 'timestamp': datetime.now().isoformat()}

def run_tool(request):
    """Main function to run the enhanced bulk email verifier tool"""
    try:
        logger.info('Starting bulk email verifier tool')
        email_column = request.form.get('email_column', 'email')
        verification_mode = request.form.get('verification_mode', 'standard')
        if verification_mode == 'deep':
            deep_check = True
        elif verification_mode == 'quick':
            deep_check = False
        else:
            deep_check = False
        if 'deep_check' in request.form:
            deep_check = request.form.get('deep_check', 'true').lower() == 'true'
        max_workers = int(request.form.get('max_workers', '10'))
        if 'file' not in request.files or not request.files['file'].filename:
            logger.error('No file provided in request')
            return {'error': 'CSV file is required', 'status': 'error', 'progress': progress, 'suggestions': suggestions, 'available_columns': available_columns, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'results': results}
        file = request.files['file']
        filename = file.filename
        logger.info(f'Received file: {filename}')
        if not filename.lower().endswith('.csv'):
            logger.error(f'Invalid file type: {filename}')
            return {'error': f'Only CSV files are supported. Received file: "{filename}". Please upload a .csv file.', 'status': 'error'}
        try:
            content = file.read().decode('utf-8')
            if not content.strip():
                return {'error': 'CSV file is empty', 'status': 'error'}
        except Exception as e:
            logger.error(f'Error reading file: {str(e)}')
            return {'error': f'Error reading file: {str(e)}', 'status': 'error'}
        try:
            lines = content.strip().split('\n')
            if not lines:
                return {'error': 'CSV file is empty', 'status': 'error'}
            first_row = lines[0].strip()
            first_row_cells = [cell.strip() for cell in first_row.split(',')]
            has_headers = not any(('@' in cell for cell in first_row_cells))
            if has_headers:
                csv_reader = csv.DictReader(io.StringIO(content))
                available_columns = csv_reader.fieldnames if csv_reader.fieldnames else []
                logger.info(f'CSV has headers. Available columns: {available_columns}')
                logger.info(f"Looking for column: '{email_column}'")
                emails = []
                for row in csv_reader:
                    if email_column in row and row[email_column]:
                        email_value = row[email_column].strip()
                        if '@' in email_value:
                            emails.append(email_value)
            else:
                logger.info('CSV appears to have no headers, using first column or column index')
                available_columns = []
                column_index = 0
                if email_column.isalpha() and len(email_column) == 1:
                    column_index = ord(email_column.upper()) - ord('A')
                elif email_column.isdigit():
                    column_index = int(email_column) - 1
                elif email_column in first_row_cells:
                    column_index = first_row_cells.index(email_column)
                else:
                    column_index = 0
                emails = []
                csv_reader = csv.reader(io.StringIO(content))
                for row in csv_reader:
                    if len(row) > column_index:
                        email_value = row[column_index].strip()
                        if email_value and '@' in email_value:
                            emails.append(email_value)
                if emails:
                    available_columns = [f"Column_{chr(ord('A') + column_index)}" if column_index < 26 else f'Column_{column_index + 1}']
            logger.info(f'Successfully read {len(emails)} emails from CSV')
        except Exception as e:
            logger.error(f'Error parsing CSV file: {str(e)}')
            import traceback
            logger.error(traceback.format_exc())
            return {'error': f'Error parsing CSV file: {str(e)}', 'status': 'error'}
        if not emails:
            suggestion_text = ''
            if available_columns:
                common_email_columns = ['email', 'Email', 'EMAIL', 'email_address', 'Email Address', 'e-mail', 'E-mail']
                suggestions = [col for col in common_email_columns if col in available_columns]
                if suggestions:
                    suggestion_text = f" Did you mean: {', '.join(suggestions)}?"
                return {'error': f'''No emails found. Column "{email_column}" not found in CSV. Available columns: {', '.join(available_columns)}.{suggestion_text} Please check the column name or ensure your CSV has a header row.''', 'status': 'error', 'available_columns': available_columns, 'suggestions': suggestions if 'suggestions' in locals() else []}
            else:
                return {'error': f'No emails found in CSV. Please ensure your CSV file contains email addresses and specify the correct column name or index (e.g., "A" for first column, "Email" for column named "Email").', 'status': 'error'}
        if len(emails) > 1000:
            emails = emails[:1000]
            warning = f'Limited to first 1000 emails for performance'
        else:
            warning = None
        verifier = BulkEmailVerifier(max_workers=max_workers)
        result = verifier.verify_bulk_emails(emails, deep_check=deep_check)
        output_filename = f"bulk_email_verification_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['email', 'is_valid', 'status', 'quality_score', 'syntax_valid', 'domain_valid', 'mx_valid', 'smtp_valid', 'disposable', 'role_account', 'processing_time', 'timestamp']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for result_item in result['results']:
                writer.writerow({'email': result_item['email'], 'is_valid': result_item['is_valid'], 'status': result_item['status'], 'quality_score': result_item['quality_score'], 'syntax_valid': result_item['checks'].get('syntax', {}).get('valid', False), 'domain_valid': result_item['checks'].get('domain', {}).get('valid', False), 'mx_valid': result_item['checks'].get('mx', {}).get('valid', False), 'smtp_valid': result_item['checks'].get('smtp', {}).get('valid', False), 'disposable': result_item['checks'].get('disposable', {}).get('disposable', False), 'role_account': result_item['checks'].get('role_account', {}).get('role_account', False), 'processing_time': result_item['processing_time'], 'timestamp': result_item['timestamp']})
        if warning:
            result['warning'] = warning
        result['download_url'] = f'/api/download/{output_filename}'
        result['filename'] = output_filename
        return result
    except Exception as e:
        logger.error(f'Error in bulk email verifier: {str(e)}')
        return {'status': 'error', 'error': str(e)}