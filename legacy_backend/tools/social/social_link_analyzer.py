import os
import uuid
from datetime import datetime
import requests
import json
import re
from urllib.parse import urlparse, parse_qs
import time

def run_tool(request):
    """Social media link analyzer - Analyze social media links and extract metadata"""
    try:
        url = request.form.get('url', '').strip()
        if not url:
            return {'error': 'URL is required', 'total_links': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'active_links': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'analysis_results': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'platform_count': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'platform_breakdown': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'inactive_links': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        try:
            parsed_url = urlparse(url)
            if not parsed_url.netloc:
                return {'error': 'Invalid URL format'}
        except:
            return {'error': 'Invalid URL format'}
        analysis_result = {'url': url, 'domain': parsed_url.netloc, 'platform': 'Unknown', 'content_type': 'Unknown', 'metadata': {}, 'preview': {}}
        domain = parsed_url.netloc.lower()
        if 'youtube.com' in domain or 'youtu.be' in domain:
            analysis_result['platform'] = 'YouTube'
            analysis_result['content_type'] = 'Video'
            if 'youtu.be' in domain:
                video_id = parsed_url.path[1:]
            else:
                query_params = parse_qs(parsed_url.query)
                video_id = query_params.get('v', [None])[0]
            if video_id:
                analysis_result['metadata']['video_id'] = video_id
                analysis_result['preview']['thumbnail'] = f'https://img.youtube.com/vi/{video_id}/maxresdefault.jpg'
                analysis_result['preview']['embed_url'] = f'https://www.youtube.com/embed/{video_id}'
        elif 'twitter.com' in domain or 'x.com' in domain:
            analysis_result['platform'] = 'Twitter/X'
            analysis_result['content_type'] = 'Post'
            path_parts = parsed_url.path.split('/')
            if len(path_parts) >= 4 and path_parts[2] == 'status':
                tweet_id = path_parts[3]
                analysis_result['metadata']['tweet_id'] = tweet_id
        elif 'instagram.com' in domain:
            analysis_result['platform'] = 'Instagram'
            analysis_result['content_type'] = 'Post/Story'
            if '/p/' in parsed_url.path:
                analysis_result['content_type'] = 'Post'
            elif '/stories/' in parsed_url.path:
                analysis_result['content_type'] = 'Story'
            elif '/reel/' in parsed_url.path:
                analysis_result['content_type'] = 'Reel'
        elif 'facebook.com' in domain or 'fb.com' in domain:
            analysis_result['platform'] = 'Facebook'
            analysis_result['content_type'] = 'Post'
        elif 'linkedin.com' in domain:
            analysis_result['platform'] = 'LinkedIn'
            analysis_result['content_type'] = 'Post'
        elif 'tiktok.com' in domain:
            analysis_result['platform'] = 'TikTok'
            analysis_result['content_type'] = 'Video'
        elif 'reddit.com' in domain:
            analysis_result['platform'] = 'Reddit'
            analysis_result['content_type'] = 'Post'
        elif 'pinterest.com' in domain:
            analysis_result['platform'] = 'Pinterest'
            analysis_result['content_type'] = 'Pin'
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                content = response.text
                title_match = re.search('<title[^>]*>([^<]+)</title>', content, re.IGNORECASE)
                if title_match:
                    analysis_result['preview']['title'] = title_match.group(1).strip()
                desc_match = re.search('<meta[^>]*name=["\\\']description["\\\'][^>]*content=["\\\']([^"\\\']+)["\\\']', content, re.IGNORECASE)
                if desc_match:
                    analysis_result['preview']['description'] = desc_match.group(1).strip()
                og_image_match = re.search('<meta[^>]*property=["\\\']og:image["\\\'][^>]*content=["\\\']([^"\\\']+)["\\\']', content, re.IGNORECASE)
                if og_image_match:
                    analysis_result['preview']['image'] = og_image_match.group(1).strip()
                og_title_match = re.search('<meta[^>]*property=["\\\']og:title["\\\'][^>]*content=["\\\']([^"\\\']+)["\\\']', content, re.IGNORECASE)
                if og_title_match:
                    analysis_result['preview']['og_title'] = og_title_match.group(1).strip()
        except Exception as e:
            analysis_result['metadata']['fetch_error'] = str(e)
        analysis_result['analyzed_at'] = datetime.now().isoformat()
        return {'success': True, 'message': f"Successfully analyzed {analysis_result['platform']} link", 'analysis': analysis_result}
    except Exception as e:
        return {'error': f'Link analysis failed: {str(e)}'}