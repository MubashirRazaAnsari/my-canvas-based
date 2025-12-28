import os
import uuid
from datetime import datetime
import re
import json

def run_tool(request):
    """Extract email addresses from text"""
    try:
        text_input = request.form.get('text_input', '')
        file = request.files.get('file')
        if not text_input and (not file):
            return {'error': 'Please provide text input or upload a file', 'emails': emails, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'extracted_emails': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if file:
            try:
                text_content = file.read().decode('utf-8')
            except UnicodeDecodeError:
                return {'error': 'File contains invalid text encoding. Please ensure the file is UTF-8 encoded.'}
        else:
            text_content = text_input
        email_pattern = '\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}\\b'
        emails = re.findall(email_pattern, text_content)
        unique_emails = []
        seen = set()
        for email in emails:
            if email.lower() not in seen:
                unique_emails.append(email)
                seen.add(email.lower())
        domains = {}
        for email in unique_emails:
            domain = email.split('@')[1].lower()
            if domain not in domains:
                domains[domain] = []
            domains[domain].append(email)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'extracted_emails_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Email Extractor Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Source: {('File' if file else 'Text Input')}\n")
            if file:
                f.write(f'Filename: {file.filename}\n')
            f.write('=' * 50 + '\n\n')
            f.write(f'Total Emails Found: {len(unique_emails)}\n')
            f.write(f'Unique Domains: {len(domains)}\n\n')
            f.write('All Emails:\n')
            for i, email in enumerate(unique_emails, 1):
                f.write(f'{i:3d}. {email}\n')
            f.write('\nEmails by Domain:\n')
            for domain, domain_emails in sorted(domains.items()):
                f.write(f'\n{domain} ({len(domain_emails)} emails):\n')
                for email in domain_emails:
                    f.write(f'  - {email}\n')
        return {'success': True, 'message': f'Successfully extracted {len(unique_emails)} email addresses', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'emails': unique_emails, 'domains': domains, 'statistics': {'total_emails': len(unique_emails), 'unique_domains': len(domains), 'source': 'file' if file else 'text', 'filename': file.filename if file else None, 'extracted_at': datetime.now().isoformat()}}
    except Exception as e:
        return {'error': f'Email extraction failed: {str(e)}'}