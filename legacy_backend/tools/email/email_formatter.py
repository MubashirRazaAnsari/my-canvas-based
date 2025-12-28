import re
import csv
import json
import io
import os
from datetime import datetime

def validate_email_syntax(email):
    """Validate email syntax using regex"""
    pattern = '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def clean_email_list(emails, remove_duplicates=True, normalize_case=True, remove_whitespace=True, validate_syntax=True):
    """Clean and process email list"""
    processed_emails = []
    invalid_emails = []
    duplicates_removed = 0
    if remove_whitespace:
        emails = [email.strip() for email in emails if email.strip()]
    if normalize_case:
        emails = [email.lower() for email in emails]
    if remove_duplicates:
        seen = set()
        original_count = len(emails)
        emails = [email for email in emails if email not in seen and (not seen.add(email))]
        duplicates_removed = original_count - len(emails)
    for email in emails:
        if validate_syntax:
            if validate_email_syntax(email):
                processed_emails.append(email)
            else:
                invalid_emails.append(email)
        else:
            processed_emails.append(email)
    return {'valid_emails': processed_emails, 'invalid_emails': invalid_emails, 'duplicates_removed': duplicates_removed, 'total_processed': len(processed_emails) + len(invalid_emails), 'valid_count': len(processed_emails), 'invalid_count': len(invalid_emails)}

def run_tool(request):
    """Main function to run the email formatter tool"""
    try:
        remove_duplicates = request.form.get('remove_duplicates', 'true').lower() == 'true'
        normalize_case = request.form.get('normalize_case', 'true').lower() == 'true'
        remove_whitespace = request.form.get('remove_whitespace', 'true').lower() == 'true'
        validate_syntax = request.form.get('validate_syntax', 'true').lower() == 'true'
        output_format = request.form.get('output_format', 'txt')
        emails = []
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            if file.filename.endswith('.csv'):
                content = file.read().decode('utf-8')
                csv_reader = csv.reader(io.StringIO(content))
                for row in csv_reader:
                    emails.extend(row)
            else:
                content = file.read().decode('utf-8')
                emails = content.split('\n')
        email_list_text = request.form.get('email_list', '')
        if email_list_text:
            emails.extend(email_list_text.split('\n'))
        if not emails:
            return {'error': 'No emails provided. Please upload a file or paste email list.', 'status': 'error', 'invalid_emails': invalid_emails, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'valid_emails': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'output_format': output_format, 'timestamp': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        result = clean_email_list(emails, remove_duplicates=remove_duplicates, normalize_case=normalize_case, remove_whitespace=remove_whitespace, validate_syntax=validate_syntax)
        output_filename = f"cleaned_emails_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        if output_format == 'txt':
            output_content = '\n'.join(result['valid_emails'])
            output_filename += '.txt'
        elif output_format == 'csv':
            output_content = '\n'.join(result['valid_emails'])
            output_filename += '.csv'
        elif output_format == 'json':
            output_content = json.dumps({'valid_emails': result['valid_emails'], 'invalid_emails': result['invalid_emails'], 'statistics': {'total_processed': result['total_processed'], 'valid_count': result['valid_count'], 'invalid_count': result['invalid_count'], 'duplicates_removed': result['duplicates_removed']}}, indent=2)
            output_filename += '.json'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(output_content)
        return {'status': 'success', 'result': {'statistics': {'total_processed': result['total_processed'], 'valid_count': result['valid_count'], 'invalid_count': result['invalid_count'], 'duplicates_removed': result['duplicates_removed']}, 'valid_emails': result['valid_emails'][:10], 'invalid_emails': result['invalid_emails'][:10], 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'output_format': output_format, 'timestamp': datetime.now().isoformat()}}
    except Exception as e:
        return {'status': 'error', 'error': str(e)}