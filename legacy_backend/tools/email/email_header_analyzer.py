import re
import email
from datetime import datetime
from typing import Dict, List, Optional
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailHeaderAnalyzer:
    """Email header analyzer for SPF, DKIM, DMARC, and spam score analysis"""

    def __init__(self):
        self.spam_keywords = ['free', 'win', 'winner', 'congratulations', 'urgent', 'act now', 'limited time', 'click here', 'buy now', 'special offer', 'no cost', 'risk free', 'guarantee', 'money back']
        self.suspicious_patterns = ['\\b(?:free|win|winner|congratulations|urgent|act now)\\b', '\\b(?:limited time|click here|buy now|special offer)\\b', '\\b(?:no cost|risk free|guarantee|money back)\\b', '\\$\\d+', '\\b\\d+%\\s*(?:off|discount|savings)\\b']

    def analyze_headers(self, headers_text: str, check_spf: bool=True, check_dkim: bool=True, check_dmarc: bool=True, calculate_spam_score: bool=True) -> Dict:
        """Analyze email headers for security and spam indicators"""
        try:
            headers = self._parse_headers(headers_text)
            spf_check = self._check_spf(headers) if check_spf else {'valid': False, 'message': 'SPF check disabled', 'record': None}
            dkim_check = self._check_dkim(headers) if check_dkim else {'valid': False, 'message': 'DKIM check disabled', 'signatures': []}
            dmarc_check = self._check_dmarc(headers) if check_dmarc else {'valid': False, 'message': 'DMARC check disabled', 'policy': None}
            spam_score = self._calculate_spam_score(headers) if calculate_spam_score else {'score': 0, 'level': 'Not calculated', 'reasons': []}
            security_score = 0
            if check_spf and spf_check['valid']:
                security_score += 1
            if check_dkim and dkim_check['valid']:
                security_score += 1
            if check_dmarc and dmarc_check['valid']:
                security_score += 1
            overall_security = self._get_security_level(security_score, spam_score['score'])
            return {'overall_security': overall_security, 'domain': self._extract_domain(headers), 'timestamp': datetime.now().isoformat(), 'checks': {'spf': spf_check, 'dkim': dkim_check, 'dmarc': dmarc_check, 'spam_score': spam_score}, 'headers': headers}
        except Exception as e:
            logger.error(f'Error analyzing headers: {str(e)}')
            return {'overall_security': 'Unknown', 'domain': 'Unknown', 'timestamp': datetime.now().isoformat(), 'checks': {'spf': {'valid': False, 'message': f'Analysis failed: {str(e)}'}, 'dkim': {'valid': False, 'message': f'Analysis failed: {str(e)}'}, 'dmarc': {'valid': False, 'message': f'Analysis failed: {str(e)}'}, 'spam_score': {'score': 0, 'level': 'Unknown', 'reasons': []}}, 'headers': {}}

    def _parse_headers(self, headers_text: str) -> Dict:
        """Parse email headers into a dictionary"""
        headers = {}
        try:
            lines = headers_text.strip().split('\n')
            current_header = None
            current_value = []
            for line in lines:
                if ':' in line and (not line.startswith(' ')):
                    if current_header:
                        headers[current_header] = ' '.join(current_value)
                    header_parts = line.split(':', 1)
                    current_header = header_parts[0].strip()
                    current_value = [header_parts[1].strip()]
                elif current_header:
                    current_value.append(line.strip())
            if current_header:
                headers[current_header] = ' '.join(current_value)
        except Exception as e:
            logger.error(f'Error parsing headers: {str(e)}')
        return headers

    def _check_spf(self, headers: Dict) -> Dict:
        """Check SPF record in headers"""
        try:
            received_spf = headers.get('Received-SPF', '')
            if not received_spf:
                return {'valid': False, 'message': 'No SPF record found in headers', 'record': None}
            if 'pass' in received_spf.lower():
                return {'valid': True, 'message': 'SPF record validation passed', 'record': received_spf}
            elif 'fail' in received_spf.lower():
                return {'valid': False, 'message': 'SPF record validation failed', 'record': received_spf}
            else:
                return {'valid': False, 'message': 'SPF record validation inconclusive', 'record': received_spf}
        except Exception as e:
            return {'valid': False, 'message': f'SPF check failed: {str(e)}', 'record': None}

    def _check_dkim(self, headers: Dict) -> Dict:
        """Check DKIM signature in headers"""
        try:
            dkim_signature = headers.get('DKIM-Signature', '')
            if not dkim_signature:
                return {'valid': False, 'message': 'No DKIM signature found in headers', 'signatures': []}
            signatures = []
            if dkim_signature:
                domain_match = re.search('d=([^;]+)', dkim_signature)
                domain = domain_match.group(1) if domain_match else 'Unknown'
                signatures.append({'domain': domain, 'signature': dkim_signature[:100] + '...' if len(dkim_signature) > 100 else dkim_signature})
            return {'valid': len(signatures) > 0, 'message': f'DKIM signature found for {len(signatures)} domain(s)' if signatures else 'No valid DKIM signature found', 'signatures': signatures}
        except Exception as e:
            return {'valid': False, 'message': f'DKIM check failed: {str(e)}', 'signatures': []}

    def _check_dmarc(self, headers: Dict) -> Dict:
        """Check DMARC policy in headers"""
        try:
            auth_results = headers.get('Authentication-Results', '')
            if not auth_results:
                return {'valid': False, 'message': 'No DMARC policy found in headers', 'policy': None}
            if 'dmarc=pass' in auth_results.lower():
                return {'valid': True, 'message': 'DMARC policy validation passed', 'policy': auth_results}
            elif 'dmarc=fail' in auth_results.lower():
                return {'valid': False, 'message': 'DMARC policy validation failed', 'policy': auth_results}
            else:
                return {'valid': False, 'message': 'DMARC policy validation inconclusive', 'policy': auth_results}
        except Exception as e:
            return {'valid': False, 'message': f'DMARC check failed: {str(e)}', 'policy': None}

    def _calculate_spam_score(self, headers: Dict) -> Dict:
        """Calculate spam score based on headers and content"""
        try:
            score = 0
            reasons = []
            subject = headers.get('Subject', '').lower()
            if subject:
                for keyword in self.spam_keywords:
                    if keyword in subject:
                        score += 2
                        reasons.append(f'Spam keyword in subject: "{keyword}"')
            content = ' '.join(headers.values()).lower()
            for pattern in self.suspicious_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    score += len(matches)
                    reasons.append(f'Suspicious pattern found: {pattern}')
            if not headers.get('Received-SPF'):
                score += 1
                reasons.append('Missing SPF record')
            if not headers.get('DKIM-Signature'):
                score += 1
                reasons.append('Missing DKIM signature')
            if not headers.get('Authentication-Results'):
                score += 1
                reasons.append('Missing authentication results')
            if score >= 10:
                level = 'High'
            elif score >= 5:
                level = 'Medium'
            elif score >= 2:
                level = 'Low'
            else:
                level = 'Very Low'
            return {'score': score, 'level': level, 'reasons': reasons[:10]}
        except Exception as e:
            return {'score': 0, 'level': 'Unknown', 'reasons': [f'Spam score calculation failed: {str(e)}']}

    def _extract_domain(self, headers: Dict) -> str:
        """Extract domain from headers"""
        try:
            from_header = headers.get('From', '')
            if from_header:
                email_match = re.search('@([^>\\s]+)', from_header)
                if email_match:
                    return email_match.group(1)
            return_path = headers.get('Return-Path', '')
            if return_path:
                email_match = re.search('@([^>\\s]+)', return_path)
                if email_match:
                    return email_match.group(1)
            return 'Unknown'
        except Exception as e:
            return 'Unknown'

    def _get_security_level(self, security_score: int, spam_score: int) -> str:
        """Determine overall security level"""
        if security_score >= 3 and spam_score <= 2:
            return 'Excellent'
        elif security_score >= 2 and spam_score <= 5:
            return 'Good'
        elif security_score >= 1 and spam_score <= 8:
            return 'Fair'
        else:
            return 'Poor'

def run_tool(request):
    """Main function to run the email header analyzer tool"""
    try:
        logger.info('Starting email header analyzer tool')
        headers_text = request.form.get('header_content', '')
        check_spf = request.form.get('check_spf', 'true').lower() == 'true'
        check_dkim = request.form.get('check_dkim', 'true').lower() == 'true'
        check_dmarc = request.form.get('check_dmarc', 'true').lower() == 'true'
        calculate_spam_score = request.form.get('calculate_spam_score', 'true').lower() == 'true'
        if not headers_text or headers_text.strip() == '':
            return {'error': 'Email headers are required. Please paste the email headers in the text area. You can copy headers from your email client by viewing the email source or raw headers.', 'status': 'error', 'overall_security': overall_security, 'checks': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'headers': headers, 'domain': domain}
        logger.info(f'Analyzing headers for {len(headers_text)} characters')
        logger.info(f'Analysis options - SPF: {check_spf}, DKIM: {check_dkim}, DMARC: {check_dmarc}, Spam Score: {calculate_spam_score}')
        analyzer = EmailHeaderAnalyzer()
        result = analyzer.analyze_headers(headers_text, check_spf, check_dkim, check_dmarc, calculate_spam_score)
        logger.info(f"Analysis complete. Security level: {result['overall_security']}")
        return result
    except Exception as e:
        logger.error(f'Error in email header analyzer: {str(e)}')
        return {'error': f'Email header analysis failed: {str(e)}', 'status': 'error'}