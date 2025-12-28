import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re
import base64

def run_tool(request):
    """JavaScript minifier - Minify JavaScript code for production"""
    try:
        js_code = request.form.get('js_code', '').strip()
        remove_comments = request.form.get('remove_comments', 'true').lower() == 'true'
        remove_whitespace = request.form.get('remove_whitespace', 'true').lower() == 'true'
        mangle_variables = request.form.get('mangle_variables', 'false').lower() == 'true'
        if not js_code:
            return {'error': 'JavaScript code is required', 'output': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'minification': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'minified': minified}
        minified_js = minify_javascript(js_code, remove_comments, remove_whitespace, mangle_variables)
        original_size = len(js_code)
        minified_size = len(minified_js)
        compression_ratio = (original_size - minified_size) / original_size * 100 if original_size > 0 else 0
        return {'success': True, 'message': f'JavaScript minified successfully - {compression_ratio:.1f}% size reduction', 'original_js': js_code, 'minified_js': minified_js, 'compression_stats': {'original_size': original_size, 'minified_size': minified_size, 'size_reduction': original_size - minified_size, 'compression_ratio': round(compression_ratio, 1)}, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'JavaScript minification failed: {str(e)}'}

def minify_javascript(js_code, remove_comments, remove_whitespace, mangle_variables):
    """Minify JavaScript code"""
    minified = js_code
    if remove_comments:
        minified = re.sub('//.*$', '', minified, flags=re.MULTILINE)
        minified = re.sub('/\\*(?!\\*)[^*]*\\*+(?:[^/*][^*]*\\*+)*/', '', minified)
    if remove_whitespace:
        minified = re.sub('^\\s+|\\s+$', '', minified, flags=re.MULTILINE)
        minified = re.sub('\\s+', ' ', minified)
        minified = re.sub('\\s*([{}();,])\\s*', '\\1', minified)
        minified = re.sub('\\s*([+\\-*/=<>!&|])\\s*', '\\1', minified)
    if mangle_variables:
        common_vars = ['element', 'item', 'index', 'value', 'data', 'result', 'temp', 'obj']
        for i, var in enumerate(common_vars):
            minified = re.sub('\\b' + var + '\\b', f'a{i}', minified)
    return minified.strip()