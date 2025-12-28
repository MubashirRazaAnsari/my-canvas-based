import re
import os
import html
import quopri
from datetime import datetime
from typing import Dict, List, Optional
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailPreview:
    """Email preview tool for rendering HTML emails and checking responsiveness"""

    def __init__(self):
        self.supported_formats = ['html', 'text', 'markdown']
        self.responsive_breakpoints = {'mobile': 480, 'tablet': 768, 'desktop': 1024}

    def preview_email(self, content: str, email_type: str='html', preview_client: str='all', device: str='desktop') -> Dict:
        """Preview email content in different modes"""
        try:
            logger.info(f'Previewing {email_type} email for {preview_client} client on {device}')
            if email_type == 'html':
                processed_content = self._process_html_content(content)
                responsive_check = self._check_responsiveness(content)
                dark_mode_check = self._check_dark_mode_support(content)
            elif email_type == 'text':
                processed_content = self._process_text_content(content)
                responsive_check = {'responsive': True, 'issues': [], 'score': 100}
                dark_mode_check = {'supported': True, 'issues': [], 'score': 100}
            elif email_type == 'markdown':
                processed_content = self._process_markdown_content(content)
                responsive_check = {'responsive': True, 'issues': [], 'score': 100}
                dark_mode_check = {'supported': True, 'issues': [], 'score': 100}
            else:
                return {'error': f'Unsupported email type: {email_type}', 'status': 'error'}
            content_analysis = self._analyze_content(processed_content)
            url_info = self._generate_preview_url(processed_content, email_type)
            overall_rating = self._calculate_overall_rating(responsive_check, dark_mode_check)
            preview_data = {'content': processed_content, 'email_type': email_type, 'preview_client': preview_client, 'device': device, 'responsive_check': responsive_check, 'dark_mode_check': dark_mode_check, 'content_analysis': content_analysis, 'preview_url': url_info['preview_url'], 'download_url': url_info['download_url'], 'filename': url_info['filename'], 'timestamp': datetime.now().isoformat(), 'overall_rating': overall_rating}
            logger.info(f'Email preview generated successfully for {email_type} content with rating: {overall_rating}')
            return preview_data
        except Exception as e:
            logger.error(f'Error previewing email: {str(e)}')
            return {'error': f'Email preview failed: {str(e)}', 'status': 'error'}

    def _analyze_content(self, content: str) -> Dict:
        """Analyze HTML content and extract metadata"""
        try:
            analysis = {'title': 'Email Preview', 'html_length': len(content), 'text_length': len(re.sub('<[^>]*>', '', content)), 'images': [], 'meta_tags': {}}
            title_match = re.search('<title>(.*?)</title>', content, re.IGNORECASE | re.DOTALL)
            if title_match:
                analysis['title'] = title_match.group(1).strip()
            img_pattern = '<img[^>]+src=["\\\']([^"\\\']+)["\\\']'
            images = re.findall(img_pattern, content, re.IGNORECASE)
            analysis['images'] = images
            meta_pattern = '<meta[^>]+name=["\\\']([^"\\\']+)["\\\'][^>]+content=["\\\']([^"\\\']+)["\\\']'
            meta_tags = re.findall(meta_pattern, content, re.IGNORECASE)
            for name, content_value in meta_tags:
                analysis['meta_tags'][name] = content_value
            charset_pattern = '<meta[^>]+charset=["\\\']?([^"\\\'>\\s]+)'
            charset_match = re.search(charset_pattern, content, re.IGNORECASE)
            if charset_match:
                analysis['meta_tags']['charset'] = charset_match.group(1)
            viewport_pattern = '<meta[^>]+name=["\\\']viewport["\\\'][^>]+content=["\\\']([^"\\\']+)["\\\']'
            viewport_match = re.search(viewport_pattern, content, re.IGNORECASE)
            if viewport_match:
                analysis['meta_tags']['viewport'] = viewport_match.group(1)
            return analysis
        except Exception as e:
            logger.error(f'Error analyzing content: {str(e)}')
            return {'title': 'Email Preview', 'html_length': len(content) if content else 0, 'text_length': 0, 'images': [], 'meta_tags': {}}

    def _calculate_overall_rating(self, responsive_check: Dict, dark_mode_check: Dict) -> str:
        """Calculate overall rating based on checks"""
        try:
            responsive_score = responsive_check.get('score', 0)
            dark_mode_score = dark_mode_check.get('score', 0)
            avg_score = (responsive_score + dark_mode_score) / 2
            if avg_score >= 90:
                return 'Excellent'
            elif avg_score >= 70:
                return 'Good'
            elif avg_score >= 50:
                return 'Fair'
            else:
                return 'Poor'
        except Exception as e:
            logger.error(f'Error calculating overall rating: {str(e)}')
            return 'Good'

    def _decode_html_content(self, content: str) -> str:
        """Decode HTML-encoded content (like from emails)"""
        try:
            try:
                decoded = quopri.decodestring(content.encode('utf-8')).decode('utf-8')
            except UnicodeDecodeError:
                decoded = quopri.decodestring(content.encode('latin-1')).decode('utf-8', errors='ignore')
            decoded = html.unescape(decoded)
            decoded = decoded.replace('=3D', '=')
            decoded = decoded.replace('=20', ' ')
            decoded = decoded.replace('=0A', '\n')
            decoded = decoded.replace('=0D', '\r')
            decoded = decoded.replace('=09', '\t')
            return decoded
        except Exception as e:
            logger.error(f'Error decoding HTML content: {str(e)}')
            cleaned = content.replace('=3D', '=')
            cleaned = cleaned.replace('=20', ' ')
            cleaned = cleaned.replace('=0A', '\n')
            cleaned = cleaned.replace('=0D', '\r')
            return cleaned

    def _process_html_content(self, content: str) -> str:
        """Process HTML content for email compatibility"""
        try:
            processed = self._decode_html_content(content.strip())
            if not processed.lower().startswith('<!doctype html>') and (not processed.lower().startswith('<html')):
                processed = f'<!DOCTYPE html>\n<html>\n{processed}\n</html>'
            if '<meta charset' not in processed.lower():
                meta_tags = '<head>\n                <meta charset="UTF-8">\n                <meta name="viewport" content="width=device-width, initial-scale=1.0">\n                <meta http-equiv="X-UA-Compatible" content="IE=edge">'
                if '<head>' in processed.lower():
                    processed = processed.replace('<head>', meta_tags)
                elif '<html>' in processed.lower():
                    processed = processed.replace('<html>', f'<html>\n{meta_tags}')
                else:
                    processed = f'{meta_tags}\n{processed}'
            if '<style>' not in processed.lower():
                email_styles = '\n                <style>\n                    body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #ffffff; }\n                    .email-container { max-width: 600px; margin: 0 auto; background-color: #ffffff; }\n                    @media only screen and (max-width: 600px) {\n                        .email-container { width: 100% !important; }\n                        body { padding: 10px !important; }\n                    }\n                </style>'
                if '<head>' in processed.lower():
                    processed = processed.replace('<head>', f'<head>{email_styles}')
                else:
                    processed = f'<head>{email_styles}</head>\n{processed}'
            return processed
        except Exception as e:
            logger.error(f'Error processing HTML content: {str(e)}')
            return content

    def _process_text_content(self, content: str) -> str:
        """Process text content for email display"""
        try:
            html_content = content.replace('\n', '<br>')
            html_content = f'<div style="font-family: monospace; white-space: pre-wrap;">{html_content}</div>'
            return html_content
        except Exception as e:
            logger.error(f'Error processing text content: {str(e)}')
            return content

    def _process_markdown_content(self, content: str) -> str:
        """Process markdown content for email display"""
        try:
            html_content = content
            html_content = re.sub('^# (.+)$', '<h1>\\1</h1>', html_content, flags=re.MULTILINE)
            html_content = re.sub('^## (.+)$', '<h2>\\1</h2>', html_content, flags=re.MULTILINE)
            html_content = re.sub('^### (.+)$', '<h3>\\1</h3>', html_content, flags=re.MULTILINE)
            html_content = re.sub('\\*\\*(.+?)\\*\\*', '<strong>\\1</strong>', html_content)
            html_content = re.sub('\\*(.+?)\\*', '<em>\\1</em>', html_content)
            html_content = re.sub('\\[([^\\]]+)\\]\\(([^)]+)\\)', '<a href="\\2">\\1</a>', html_content)
            html_content = html_content.replace('\n', '<br>')
            return html_content
        except Exception as e:
            logger.error(f'Error processing markdown content: {str(e)}')
            return content

    def _check_responsiveness(self, content: str) -> Dict:
        """Check if HTML content is responsive"""
        try:
            issues = []
            if 'viewport' not in content.lower():
                issues.append('Missing viewport meta tag')
            if '@media' not in content.lower():
                issues.append('No responsive CSS media queries found')
            fixed_width_patterns = ['width:\\s*\\d+px', 'width="\\d+"', 'style="[^"]*width:\\s*\\d+px']
            for pattern in fixed_width_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    issues.append('Fixed width elements may not be responsive')
                    break
            if '<table' in content.lower() and 'width=' in content.lower():
                issues.append('Table-based layout may not be responsive')
            return {'responsive': len(issues) == 0, 'issues': issues, 'score': max(0, 100 - len(issues) * 20)}
        except Exception as e:
            logger.error(f'Error checking responsiveness: {str(e)}')
            return {'responsive': False, 'issues': [f'Responsiveness check failed: {str(e)}'], 'score': 0}

    def _check_dark_mode_support(self, content: str) -> Dict:
        """Check if HTML content supports dark mode"""
        try:
            issues = []
            dark_mode_patterns = ['@media\\s*\\(prefers-color-scheme:\\s*dark\\)', '\\[data-theme="dark"\\]', '\\.dark-mode', 'prefers-color-scheme:\\s*dark']
            has_dark_mode = False
            for pattern in dark_mode_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    has_dark_mode = True
                    break
            if not has_dark_mode:
                issues.append('No dark mode CSS detected')
            color_patterns = ['color:\\s*#[0-9a-fA-F]{3,6}', 'background-color:\\s*#[0-9a-fA-F]{3,6}', 'color:\\s*rgb\\(', 'background-color:\\s*rgb\\(']
            for pattern in color_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    issues.append('Hardcoded colors may not adapt to dark mode')
                    break
            return {'supported': len(issues) == 0, 'issues': issues, 'score': max(0, 100 - len(issues) * 25)}
        except Exception as e:
            logger.error(f'Error checking dark mode support: {str(e)}')
            return {'supported': False, 'issues': [f'Dark mode check failed: {str(e)}'], 'score': 0}

    def _generate_preview_url(self, content: str, email_type: str) -> Dict:
        """Generate a preview URL and download info for the email content"""
        try:
            os.makedirs('uploads', exist_ok=True)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            filename = f'email_preview_{timestamp}.html'
            filepath = os.path.join('uploads', filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            preview_url = f'/uploads/{filename}'
            download_url = f'/download/{filename}'
            return {'preview_url': preview_url, 'download_url': download_url, 'filename': filename, 'filepath': filepath}
        except Exception as e:
            logger.error(f'Error generating preview URL: {str(e)}')
            return {'preview_url': '', 'download_url': '', 'filename': '', 'filepath': ''}

def run_tool(request):
    """Main function to run the email preview tool"""
    try:
        logger.info('Starting email preview tool')
        content = request.form.get('html_content', '')
        preview_client = request.form.get('preview_client', 'all')
        device = request.form.get('device', 'desktop')
        email_type = 'html'
        if not content or content.strip() == '':
            return {'error': 'Email content is required. Please paste your email content in the text area.', 'status': 'error', 'content': content, 'responsive_check': responsive_check, 'overall_rating': overall_rating, 'preview_url': preview_url, 'content_analysis': content_analysis, 'dark_mode_check': dark_mode_check}
        logger.info(f'Previewing {email_type} email for {preview_client} client on {device} with {len(content)} characters')
        preview_tool = EmailPreview()
        result = preview_tool.preview_email(content, email_type, preview_client, device)
        logger.info(f'Email preview generated successfully')
        return result
    except Exception as e:
        logger.error(f'Error in email preview tool: {str(e)}')
        return {'error': f'Email preview failed: {str(e)}', 'status': 'error'}