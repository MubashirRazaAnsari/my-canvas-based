import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re
import base64

def run_tool(request):
    """CSS minifier - Minify CSS code for production"""
    try:
        css_code = request.form.get('css_code', '').strip()
        remove_comments = request.form.get('remove_comments', 'true').lower() == 'true'
        remove_whitespace = request.form.get('remove_whitespace', 'true').lower() == 'true'
        if not css_code:
            return {'error': 'CSS code is required', 'output': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'minification': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'minified': minified}
        minified_css = minify_css(css_code, remove_comments, remove_whitespace)
        original_size = len(css_code)
        minified_size = len(minified_css)
        compression_ratio = (original_size - minified_size) / original_size * 100 if original_size > 0 else 0
        return {'success': True, 'message': f'CSS minified successfully - {compression_ratio:.1f}% size reduction', 'original_css': css_code, 'minified_css': minified_css, 'compression_stats': {'original_size': original_size, 'minified_size': minified_size, 'size_reduction': original_size - minified_size, 'compression_ratio': round(compression_ratio, 1)}, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'CSS minification failed: {str(e)}'}

def minify_css(css_code, remove_comments, remove_whitespace):
    """Minify CSS code"""
    minified = css_code
    if remove_comments:
        minified = re.sub('/\\*.*?\\*/', '', minified, flags=re.DOTALL)
    if remove_whitespace:
        minified = re.sub('^\\s+|\\s+$', '', minified, flags=re.MULTILINE)
        minified = re.sub('\\s+', ' ', minified)
        minified = re.sub('\\s*{\\s*', '{', minified)
        minified = re.sub('\\s*}\\s*', '}', minified)
        minified = re.sub('\\s*;\\s*', ';', minified)
        minified = re.sub('\\s*:\\s*', ':', minified)
        minified = re.sub('\\s*,\\s*', ',', minified)
        minified = re.sub('\\s+;', ';', minified)
        minified = re.sub(':\\s+', ':', minified)
    return minified.strip()