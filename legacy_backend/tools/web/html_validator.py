import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re
import base64

def run_tool(request):
    """HTML validator - Validate HTML markup and check for errors"""
    try:
        html_code = request.form.get('html_code', '').strip()
        check_accessibility = request.form.get('check_accessibility', 'true').lower() == 'true'
        check_seo = request.form.get('check_seo', 'true').lower() == 'true'
        check_performance = request.form.get('check_performance', 'true').lower() == 'true'
        if not html_code:
            return {'error': 'HTML code is required', 'validation': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'errors': errors, 'warnings': warnings}
        validation_results = validate_html(html_code, check_accessibility, check_seo, check_performance)
        return {'success': True, 'message': f"HTML validation completed - {len(validation_results['errors'])} errors, {len(validation_results['warnings'])} warnings", 'html_code': html_code, 'validation_results': validation_results, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'HTML validation failed: {str(e)}'}

def validate_html(html_code, check_accessibility, check_seo, check_performance):
    """Validate HTML code"""
    errors = []
    warnings = []
    suggestions = []
    if not re.search('<!DOCTYPE\\s+html>', html_code, re.IGNORECASE):
        errors.append({'type': 'structure', 'message': 'Missing DOCTYPE declaration', 'line': 1, 'severity': 'error'})
    if not re.search('<html[^>]*>', html_code, re.IGNORECASE):
        errors.append({'type': 'structure', 'message': 'Missing <html> tag', 'line': 1, 'severity': 'error'})
    if not re.search('<head[^>]*>', html_code, re.IGNORECASE):
        errors.append({'type': 'structure', 'message': 'Missing <head> tag', 'line': 1, 'severity': 'error'})
    if not re.search('<body[^>]*>', html_code, re.IGNORECASE):
        errors.append({'type': 'structure', 'message': 'Missing <body> tag', 'line': 1, 'severity': 'error'})
    open_tags = []
    lines = html_code.split('\n')
    for line_num, line in enumerate(lines, 1):
        for match in re.finditer('<([a-zA-Z][a-zA-Z0-9]*)[^>]*>', line):
            tag = match.group(1).lower()
            if tag not in ['br', 'hr', 'img', 'input', 'meta', 'link']:
                open_tags.append((tag, line_num))
        for match in re.finditer('</([a-zA-Z][a-zA-Z0-9]*)>', line):
            tag = match.group(1).lower()
            if open_tags and open_tags[-1][0] == tag:
                open_tags.pop()
            else:
                errors.append({'type': 'structure', 'message': f'Unexpected closing tag </{tag}>', 'line': line_num, 'severity': 'error'})
    for tag, line_num in open_tags:
        errors.append({'type': 'structure', 'message': f'Unclosed tag <{tag}>', 'line': line_num, 'severity': 'error'})
    if check_accessibility:
        if not re.search('<title[^>]*>', html_code, re.IGNORECASE):
            warnings.append({'type': 'accessibility', 'message': 'Missing <title> tag', 'line': 1, 'severity': 'warning'})
        if not re.search('alt\\s*=', html_code, re.IGNORECASE):
            warnings.append({'type': 'accessibility', 'message': 'Images should have alt attributes', 'line': 1, 'severity': 'warning'})
        if not re.search('lang\\s*=', html_code, re.IGNORECASE):
            warnings.append({'type': 'accessibility', 'message': 'HTML should have lang attribute', 'line': 1, 'severity': 'warning'})
    if check_seo:
        if not re.search('<meta[^>]*name\\s*=\\s*["\\\']description["\\\'][^>]*>', html_code, re.IGNORECASE):
            warnings.append({'type': 'seo', 'message': 'Missing meta description', 'line': 1, 'severity': 'warning'})
        if not re.search('<meta[^>]*name\\s*=\\s*["\\\']keywords["\\\'][^>]*>', html_code, re.IGNORECASE):
            warnings.append({'type': 'seo', 'message': 'Missing meta keywords', 'line': 1, 'severity': 'warning'})
        if not re.search('<h1[^>]*>', html_code, re.IGNORECASE):
            warnings.append({'type': 'seo', 'message': 'Missing H1 heading', 'line': 1, 'severity': 'warning'})
    if check_performance:
        if re.search('<script[^>]*src\\s*=', html_code, re.IGNORECASE):
            warnings.append({'type': 'performance', 'message': 'Consider using async or defer for script tags', 'line': 1, 'severity': 'warning'})
        if re.search('<link[^>]*rel\\s*=\\s*["\\\']stylesheet["\\\'][^>]*>', html_code, re.IGNORECASE):
            warnings.append({'type': 'performance', 'message': 'Consider optimizing CSS delivery', 'line': 1, 'severity': 'warning'})
    if not errors and (not warnings):
        suggestions.append('HTML structure looks good!')
    if len(errors) == 0:
        suggestions.append('No structural errors found')
    if len(warnings) == 0:
        suggestions.append('No warnings found')
    return {'errors': errors, 'warnings': warnings, 'suggestions': suggestions, 'summary': {'total_errors': len(errors), 'total_warnings': len(warnings), 'total_suggestions': len(suggestions)}}