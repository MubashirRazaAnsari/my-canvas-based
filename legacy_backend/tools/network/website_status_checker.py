import os
import uuid
from datetime import datetime
import requests
import json
from urllib.parse import urlparse

def run_tool(request):
    """Check if a website is up and get response details"""
    try:
        url = request.form.get('url', '').strip()
        timeout = request.form.get('timeout', 10, type=int)
        follow_redirects = request.form.get('follow_redirects', 'true') == 'true'
        if not url:
            return {'error': 'URL is required', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'url': url, 'status_data': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        try:
            parsed_url = urlparse(url)
            if not parsed_url.netloc:
                return {'error': 'Invalid URL format'}
        except:
            return {'error': 'Invalid URL format'}
        try:
            response = requests.get(url, timeout=timeout, allow_redirects=follow_redirects, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
            response_info = {'url': response.url, 'status_code': response.status_code, 'status_text': response.reason, 'response_time': response.elapsed.total_seconds(), 'content_length': len(response.content), 'headers': dict(response.headers), 'is_up': response.status_code < 400, 'final_url': response.url if follow_redirects else url}
            if response.history:
                response_info['redirects'] = [{'url': r.url, 'status_code': r.status_code, 'status_text': r.reason} for r in response.history]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            unique_id = str(uuid.uuid4())[:8]
            output_filename = f'website_check_{timestamp}_{unique_id}.txt'
            output_path = os.path.join('static', output_filename)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f'Website Status Check Results\n')
                f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f'URL: {url}\n')
                f.write(f'Timeout: {timeout} seconds\n')
                f.write(f'Follow Redirects: {follow_redirects}\n')
                f.write('=' * 50 + '\n\n')
                f.write(f"Status: {('UP' if response_info['is_up'] else 'DOWN')}\n")
                f.write(f"Status Code: {response_info['status_code']} {response_info['status_text']}\n")
                f.write(f"Response Time: {response_info['response_time']:.3f} seconds\n")
                f.write(f"Content Length: {response_info['content_length']} bytes\n")
                f.write(f"Final URL: {response_info['final_url']}\n\n")
                if response_info.get('redirects'):
                    f.write('Redirects:\n')
                    for i, redirect in enumerate(response_info['redirects'], 1):
                        f.write(f"{i}. {redirect['url']} ({redirect['status_code']} {redirect['status_text']})\n")
                    f.write('\n')
                f.write('Response Headers:\n')
                for header, value in response_info['headers'].items():
                    f.write(f'{header}: {value}\n')
            return {'success': True, 'message': f"Website is {('UP' if response_info['is_up'] else 'DOWN')}", 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'response_info': response_info, 'statistics': {'url': url, 'status_code': response_info['status_code'], 'response_time': response_info['response_time'], 'content_length': response_info['content_length'], 'is_up': response_info['is_up'], 'redirects_count': len(response_info.get('redirects', []))}}
        except requests.exceptions.Timeout:
            return {'error': f'Request timed out after {timeout} seconds'}
        except requests.exceptions.ConnectionError:
            return {'error': 'Connection failed - website may be down'}
        except requests.exceptions.RequestException as e:
            return {'error': f'Request failed: {str(e)}'}
    except Exception as e:
        return {'error': f'Website check failed: {str(e)}'}