import os
import uuid
from datetime import datetime
import json
import base64
import hashlib
import hmac
import secrets
import string
from datetime import datetime, timedelta

def run_tool(request):
    """API request builder - Build and test API requests"""
    try:
        method = request.form.get('method', 'GET').upper()
        url = request.form.get('url', '').strip()
        headers = request.form.get('headers', '{}')
        body = request.form.get('body', '')
        auth_type = request.form.get('auth_type', 'none')
        auth_token = request.form.get('auth_token', '')
        auth_username = request.form.get('auth_username', '')
        auth_password = request.form.get('auth_password', '')
        if not url:
            return {'error': 'URL is required', 'response_body': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'request_method': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'response_status': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'request_url': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'server': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'request_headers': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'code_examples': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'response_headers': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'request_body': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'response_time': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'content_length': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'content_type': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if method not in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']:
            return {'error': 'Invalid HTTP method'}
        try:
            headers_dict = json.loads(headers) if headers else {}
        except json.JSONDecodeError:
            return {'error': 'Invalid JSON headers'}
        if auth_type == 'bearer' and auth_token:
            headers_dict['Authorization'] = f'Bearer {auth_token}'
        elif auth_type == 'basic' and auth_username and auth_password:
            credentials = base64.b64encode(f'{auth_username}:{auth_password}'.encode()).decode()
            headers_dict['Authorization'] = f'Basic {credentials}'
        elif auth_type == 'api_key' and auth_token:
            headers_dict['X-API-Key'] = auth_token
        request_data = {'method': method, 'url': url, 'headers': headers_dict, 'body': body if body else None, 'timestamp': datetime.now().isoformat()}
        curl_command = generate_curl_command(request_data)
        js_code = generate_js_code(request_data)
        python_code = generate_python_code(request_data)
        test_curl = generate_test_curl(request_data)
        return {'success': True, 'message': 'API request built successfully', 'request': request_data, 'code_examples': {'curl': curl_command, 'javascript': js_code, 'python': python_code, 'test_curl': test_curl}, 'auth_info': {'type': auth_type, 'configured': bool(auth_type == 'bearer' and auth_token or (auth_type == 'basic' and auth_username and auth_password) or (auth_type == 'api_key' and auth_token) or (auth_type == 'none'))}}
    except Exception as e:
        return {'error': f'API request building failed: {str(e)}'}

def generate_curl_command(request_data):
    """Generate cURL command"""
    curl_parts = [f"curl -X {request_data['method']}"]
    for key, value in request_data['headers'].items():
        curl_parts.append(f'-H "{key}: {value}"')
    if request_data['body']:
        curl_parts.append(f"-d '{request_data['body']}'")
    curl_parts.append(f'''"{request_data['url']}"''')
    return ' \\\n  '.join(curl_parts)

def generate_js_code(request_data):
    """Generate JavaScript fetch code"""
    js_code = f"const response = await fetch('{request_data['url']}', {{\n  method: '{request_data['method']}',"
    if request_data['headers']:
        js_code += '\n  headers: {'
        for key, value in request_data['headers'].items():
            js_code += f"\n    '{key}': '{value}',"
        js_code += '\n  },'
    if request_data['body']:
        js_code += f"\n  body: `{request_data['body']}`"
    js_code += '\n});\n\nconst data = await response.json();\nconsole.log(data);'
    return js_code

def generate_python_code(request_data):
    """Generate Python requests code"""
    python_code = f'import requests\n\n'
    if request_data['headers']:
        python_code += 'headers = {\n'
        for key, value in request_data['headers'].items():
            python_code += f"    '{key}': '{value}',\n"
        python_code += '}\n\n'
    else:
        python_code += 'headers = {}\n\n'
    if request_data['body']:
        python_code += f"data = '''{request_data['body']}'''\n\n"
        python_code += f"response = requests.{request_data['method'].lower()}('{request_data['url']}', headers=headers, data=data)\n"
    else:
        python_code += f"response = requests.{request_data['method'].lower()}('{request_data['url']}', headers=headers)\n"
    python_code += '\nprint(response.status_code)\nprint(response.json())'
    return python_code

def generate_test_curl(request_data):
    """Generate test cURL command with verbose output"""
    curl_parts = [f"curl -X {request_data['method']} -v"]
    for key, value in request_data['headers'].items():
        curl_parts.append(f'-H "{key}: {value}"')
    if request_data['body']:
        curl_parts.append(f"-d '{request_data['body']}'")
    curl_parts.append(f'''"{request_data['url']}"''')
    return ' \\\n  '.join(curl_parts)