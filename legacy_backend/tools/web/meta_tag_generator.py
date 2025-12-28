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
    """Meta tag generator - Generate SEO meta tags for websites"""
    try:
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        keywords = request.form.get('keywords', '').strip()
        url = request.form.get('url', '').strip()
        author = request.form.get('author', '').strip()
        image_url = request.form.get('image_url', '').strip()
        if not title:
            return {'error': 'Title is required', 'social_tags': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'seo_tags': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'essential_tags': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'html_code': html_code, 'generated_tags': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'recommendations': recommendations, 'page_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'tag_count': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not description:
            return {'error': 'Description is required'}
        meta_tags = {'basic': {}, 'open_graph': {}, 'twitter': {}, 'additional': {}}
        meta_tags['basic'] = {'title': title, 'description': description, 'keywords': keywords, 'author': author, 'robots': 'index, follow', 'viewport': 'width=device-width, initial-scale=1.0', 'charset': 'UTF-8'}
        meta_tags['open_graph'] = {'og:title': title, 'og:description': description, 'og:type': 'website', 'og:url': url, 'og:site_name': urlparse(url).netloc if url else 'Website', 'og:image': image_url, 'og:image:width': '1200', 'og:image:height': '630', 'og:locale': 'en_US'}
        meta_tags['twitter'] = {'twitter:card': 'summary_large_image', 'twitter:title': title, 'twitter:description': description, 'twitter:image': image_url, 'twitter:site': '@website', 'twitter:creator': f'@{author}' if author else '@website'}
        meta_tags['additional'] = {'theme-color': '#000000', 'msapplication-TileColor': '#000000', 'apple-mobile-web-app-capable': 'yes', 'apple-mobile-web-app-status-bar-style': 'black-translucent', 'format-detection': 'telephone=no'}
        html_code = generate_html_meta_tags(meta_tags)
        json_ld = generate_json_ld(title, description, url, author)
        recommendations = generate_recommendations(title, description, keywords, url)
        return {'success': True, 'message': 'Meta tags generated successfully', 'meta_tags': meta_tags, 'html_code': html_code, 'json_ld': json_ld, 'recommendations': recommendations}
    except Exception as e:
        return {'error': f'Meta tag generation failed: {str(e)}'}

def generate_html_meta_tags(meta_tags):
    """Generate HTML meta tags code"""
    html = '<!-- Basic Meta Tags -->\n'
    for key, value in meta_tags['basic'].items():
        if value:
            if key == 'title':
                html += f'<title>{value}</title>\n'
            elif key == 'charset':
                html += f'<meta charset="{value}">\n'
            else:
                html += f'<meta name="{key}" content="{value}">\n'
    html += '\n<!-- Open Graph Meta Tags -->\n'
    for key, value in meta_tags['open_graph'].items():
        if value:
            html += f'<meta property="{key}" content="{value}">\n'
    html += '\n<!-- Twitter Card Meta Tags -->\n'
    for key, value in meta_tags['twitter'].items():
        if value:
            html += f'<meta name="{key}" content="{value}">\n'
    html += '\n<!-- Additional Meta Tags -->\n'
    for key, value in meta_tags['additional'].items():
        if value:
            html += f'<meta name="{key}" content="{value}">\n'
    return html

def generate_json_ld(title, description, url, author):
    """Generate JSON-LD structured data"""
    json_ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'description': description, 'url': url, 'author': {'@type': 'Person', 'name': author} if author else None, 'publisher': {'@type': 'Organization', 'name': urlparse(url).netloc if url else 'Website'}, 'datePublished': datetime.now().isoformat(), 'dateModified': datetime.now().isoformat()}
    json_ld = {k: v for k, v in json_ld.items() if v is not None}
    return json.dumps(json_ld, indent=2)

def generate_recommendations(title, description, keywords, url):
    """Generate SEO recommendations"""
    recommendations = []
    if len(title) > 60:
        recommendations.append('Title is too long (should be under 60 characters)')
    elif len(title) < 30:
        recommendations.append('Title could be longer (aim for 30-60 characters)')
    if len(description) > 160:
        recommendations.append('Description is too long (should be under 160 characters)')
    elif len(description) < 120:
        recommendations.append('Description could be longer (aim for 120-160 characters)')
    if keywords:
        keyword_count = len(keywords.split(','))
        if keyword_count > 10:
            recommendations.append('Too many keywords (aim for 5-10 keywords)')
        elif keyword_count < 3:
            recommendations.append('Consider adding more keywords (aim for 5-10 keywords)')
    if url:
        if len(url) > 100:
            recommendations.append('URL is too long (should be under 100 characters)')
        if '_' in url:
            recommendations.append('Use hyphens instead of underscores in URL')
    recommendations.extend(['Add a favicon to your website', 'Create a robots.txt file', 'Submit your sitemap to Google Search Console', 'Use HTTPS for better security and SEO', 'Optimize images with alt text and proper sizing'])
    return recommendations