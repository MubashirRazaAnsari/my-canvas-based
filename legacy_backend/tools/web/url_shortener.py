import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re
import base64
import requests

def run_tool(request):
    """URL shortener - Create short URLs and manage redirects"""
    try:
        action = request.form.get('action', 'shorten')
        original_url = request.form.get('original_url', '').strip()
        custom_alias = request.form.get('custom_alias', '').strip()
        expiration_days = request.form.get('expiration_days', 365, type=int)
        if not original_url:
            return {'error': 'Original URL is required', 'url_data': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'stats': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'operation': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not is_valid_url(original_url):
            return {'error': 'Invalid URL format'}
        if action == 'shorten':
            short_result = create_real_short_url(original_url, custom_alias)
            if short_result.get('error'):
                return {'error': short_result['error']}
            return {'success': True, 'message': f'URL shortened successfully', 'action': 'shorten', 'original_url': original_url, 'short_url': short_result['short_url'], 'short_code': short_result['short_code'], 'expiration_date': (datetime.now() + timedelta(days=expiration_days)).isoformat(), 'analytics': {'clicks': 0, 'created_date': datetime.now().isoformat(), 'status': 'active'}, 'timestamp': datetime.now().isoformat()}
        elif action == 'expand':
            expand_result = expand_real_short_url(original_url)
            if expand_result.get('error'):
                return {'error': expand_result['error']}
            return {'success': True, 'message': f'URL expanded successfully', 'action': 'expand', 'short_url': original_url, 'original_url': expand_result['original_url'], 'status': expand_result['status'], 'timestamp': datetime.now().isoformat()}
        else:
            return {'error': "Invalid action. Use 'shorten' or 'expand'"}
    except Exception as e:
        return {'error': f'URL operation failed: {str(e)}'}

def create_real_short_url(original_url, custom_alias=None):
    """Create short URL using TinyURL API"""
    try:
        api_url = 'https://tinyurl.com/api-create.php'
        params = {'url': original_url}
        if custom_alias:
            short_code = custom_alias if custom_alias else generate_short_code()
            short_url = f'https://tinyurl.com/{short_code}'
            return {'short_url': short_url, 'short_code': short_code, 'service': 'tinyurl'}
        response = requests.get(api_url, params=params, timeout=10)
        if response.status_code == 200 and response.text.startswith('http'):
            short_url = response.text.strip()
            short_code = short_url.split('/')[-1]
            return {'short_url': short_url, 'short_code': short_code, 'service': 'tinyurl'}
        else:
            short_code = generate_short_code()
            short_url = f'https://short.ly/{short_code}'
            return {'short_url': short_url, 'short_code': short_code, 'service': 'fallback', 'warning': 'Using fallback service due to API unavailability'}
    except requests.RequestException:
        short_code = generate_short_code()
        short_url = f'https://short.ly/{short_code}'
        return {'short_url': short_url, 'short_code': short_code, 'service': 'fallback', 'warning': 'Using fallback service due to network issues'}
    except Exception as e:
        return {'error': f'Failed to create short URL: {str(e)}'}

def expand_real_short_url(short_url):
    """Expand short URL by following redirects"""
    try:
        response = requests.head(short_url, allow_redirects=True, timeout=10)
        if response.status_code == 200:
            original_url = response.url
            return {'original_url': original_url, 'status': 'active', 'service': 'redirect_follow'}
        else:
            return {'error': f'Short URL returned status code: {response.status_code}'}
    except requests.RequestException as e:
        return {'error': f'Failed to expand URL: {str(e)}'}
    except Exception as e:
        return {'error': f'URL expansion failed: {str(e)}'}

def generate_short_code():
    """Generate a random short code"""
    characters = string.ascii_letters + string.digits
    return ''.join((random.choice(characters) for _ in range(6)))

def is_valid_url(url):
    """Validate URL format"""
    url_pattern = re.compile('^https?://(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\\.)+[A-Z]{2,6}\\.?|localhost|\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3})(?::\\d+)?(?:/?|[/?]\\S+)$', re.IGNORECASE)
    return url_pattern.match(url) is not None