import os
import uuid
from datetime import datetime
import re
import json

def run_tool(request):
    """Extract URLs from text"""
    try:
        text_input = request.form.get('text_input', '')
        file = request.files.get('file')
        if not text_input and (not file):
            return {'error': 'Please provide text input or upload a file', 'urls': urls, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'extracted_urls': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if file:
            try:
                text_content = file.read().decode('utf-8')
            except UnicodeDecodeError:
                return {'error': 'File contains invalid text encoding. Please ensure the file is UTF-8 encoded.'}
        else:
            text_content = text_input
        url_pattern = 'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\\\(\\\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        urls = re.findall(url_pattern, text_content)
        unique_urls = []
        seen = set()
        for url in urls:
            if url.lower() not in seen:
                unique_urls.append(url)
                seen.add(url.lower())
        domains = {}
        for url in unique_urls:
            try:
                from urllib.parse import urlparse
                parsed = urlparse(url)
                domain = parsed.netloc.lower()
                if domain not in domains:
                    domains[domain] = []
                domains[domain].append(url)
            except:
                continue
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'extracted_urls_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'URL Extractor Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Source: {('File' if file else 'Text Input')}\n")
            if file:
                f.write(f'Filename: {file.filename}\n')
            f.write('=' * 50 + '\n\n')
            f.write(f'Total URLs Found: {len(unique_urls)}\n')
            f.write(f'Unique Domains: {len(domains)}\n\n')
            f.write('All URLs:\n')
            for i, url in enumerate(unique_urls, 1):
                f.write(f'{i:3d}. {url}\n')
            f.write('\nURLs by Domain:\n')
            for domain, domain_urls in sorted(domains.items()):
                f.write(f'\n{domain} ({len(domain_urls)} URLs):\n')
                for url in domain_urls:
                    f.write(f'  - {url}\n')
        return {'success': True, 'message': f'Successfully extracted {len(unique_urls)} URLs', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'urls': unique_urls, 'domains': domains, 'statistics': {'total_urls': len(unique_urls), 'unique_domains': len(domains), 'source': 'file' if file else 'text', 'filename': file.filename if file else None, 'extracted_at': datetime.now().isoformat()}}
    except Exception as e:
        return {'error': f'URL extraction failed: {str(e)}'}