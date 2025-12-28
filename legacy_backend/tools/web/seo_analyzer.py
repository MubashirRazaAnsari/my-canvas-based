import os
import uuid
from datetime import datetime
import requests
import json
import re
from urllib.parse import urlparse, parse_qs
import time
from bs4 import BeautifulSoup

def run_tool(request):
    """SEO analyzer - Analyze website SEO metrics and provide recommendations"""
    try:
        url = request.form.get('url', '').strip()
        if not url:
            return {'error': 'URL is required', 'content_seo': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'overall_score': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'recommendations': recommendations, 'issues': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'technical_seo': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        try:
            parsed_url = urlparse(url)
            if not parsed_url.netloc:
                return {'error': 'Invalid URL format'}
        except:
            return {'error': 'Invalid URL format'}
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        try:
            response = requests.get(url, headers=headers, timeout=15)
            if response.status_code != 200:
                return {'error': f'Failed to fetch website. Status code: {response.status_code}'}
            content = response.text
            soup = BeautifulSoup(content, 'html.parser')
        except requests.RequestException as e:
            return {'error': f'Failed to fetch website: {str(e)}'}
        seo_analysis = {'url': url, 'domain': parsed_url.netloc, 'analysis_date': datetime.now().isoformat(), 'basic_info': {}, 'meta_tags': {}, 'content_analysis': {}, 'technical_seo': {}, 'recommendations': []}
        seo_analysis['basic_info'] = {'title': soup.title.string if soup.title else 'No title found', 'description': '', 'keywords': '', 'canonical': '', 'robots': ''}
        meta_tags = {}
        for meta in soup.find_all('meta'):
            name = meta.get('name') or meta.get('property')
            content = meta.get('content')
            if name and content:
                meta_tags[name] = content
        seo_analysis['meta_tags'] = meta_tags
        seo_analysis['basic_info']['description'] = meta_tags.get('description', 'No description found')
        seo_analysis['basic_info']['keywords'] = meta_tags.get('keywords', 'No keywords found')
        seo_analysis['basic_info']['canonical'] = soup.find('link', rel='canonical')
        seo_analysis['basic_info']['robots'] = meta_tags.get('robots', 'No robots meta found')
        headings = {}
        for i in range(1, 7):
            h_tags = soup.find_all(f'h{i}')
            headings[f'h{i}'] = [h.get_text().strip() for h in h_tags]
        seo_analysis['content_analysis'] = {'headings': headings, 'total_headings': sum((len(h) for h in headings.values())), 'images': len(soup.find_all('img')), 'links': len(soup.find_all('a')), 'internal_links': 0, 'external_links': 0, 'word_count': len(soup.get_text().split())}
        for link in soup.find_all('a', href=True):
            href = link['href']
            if href.startswith('http'):
                if parsed_url.netloc in href:
                    seo_analysis['content_analysis']['internal_links'] += 1
                else:
                    seo_analysis['content_analysis']['external_links'] += 1
        seo_analysis['technical_seo'] = {'has_favicon': bool(soup.find('link', rel='icon') or soup.find('link', rel='shortcut icon')), 'has_sitemap': False, 'has_robots_txt': False, 'has_ssl': url.startswith('https://'), 'page_size': len(content), 'load_time': 'Unknown'}
        try:
            sitemap_url = f'{parsed_url.scheme}://{parsed_url.netloc}/sitemap.xml'
            sitemap_response = requests.head(sitemap_url, timeout=5)
            seo_analysis['technical_seo']['has_sitemap'] = sitemap_response.status_code == 200
        except:
            pass
        try:
            robots_url = f'{parsed_url.scheme}://{parsed_url.netloc}/robots.txt'
            robots_response = requests.head(robots_url, timeout=5)
            seo_analysis['technical_seo']['has_robots_txt'] = robots_response.status_code == 200
        except:
            pass
        recommendations = []
        title = seo_analysis['basic_info']['title']
        if not title or title == 'No title found':
            recommendations.append('Add a descriptive title tag')
        elif len(title) > 60:
            recommendations.append('Title tag is too long (should be under 60 characters)')
        elif len(title) < 30:
            recommendations.append('Title tag could be longer (aim for 30-60 characters)')
        description = seo_analysis['basic_info']['description']
        if not description or description == 'No description found':
            recommendations.append('Add a meta description')
        elif len(description) > 160:
            recommendations.append('Meta description is too long (should be under 160 characters)')
        elif len(description) < 120:
            recommendations.append('Meta description could be longer (aim for 120-160 characters)')
        if not seo_analysis['content_analysis']['headings']['h1']:
            recommendations.append('Add an H1 heading')
        elif len(seo_analysis['content_analysis']['headings']['h1']) > 1:
            recommendations.append('Use only one H1 heading per page')
        images = soup.find_all('img')
        images_without_alt = [img for img in images if not img.get('alt')]
        if images_without_alt:
            recommendations.append(f'Add alt text to {len(images_without_alt)} images')
        if not seo_analysis['technical_seo']['has_ssl']:
            recommendations.append('Implement SSL certificate (HTTPS)')
        if not seo_analysis['technical_seo']['has_sitemap']:
            recommendations.append('Create and submit XML sitemap')
        if not seo_analysis['technical_seo']['has_robots_txt']:
            recommendations.append('Create robots.txt file')
        seo_analysis['recommendations'] = recommendations
        score = 100
        score -= len(recommendations) * 5
        score = max(0, score)
        seo_analysis['seo_score'] = score
        return {'success': True, 'message': f'SEO analysis completed with score: {score}/100', 'analysis': seo_analysis}
    except Exception as e:
        return {'error': f'SEO analysis failed: {str(e)}'}